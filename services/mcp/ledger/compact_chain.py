# SPDX-License-Identifier: Apache-2.0
"""
Compact Cryptographic Ledger Engine for ComputeMesh.
Append-only chain with Merkle batching, SQLite storage, and tamper-evident proof validation.
"""

from __future__ import annotations

import contextlib
import json
import logging
import os
import sqlite3
import sys
import threading
from collections.abc import Generator
from pathlib import Path
from typing import Any

from .block import LedgerBlock, ProofOfExecutionReceipt
from .merkle_tree import MerkleTree, sha256_hash

logger = logging.getLogger("ComputeMesh.MCP.Ledger")

GENESIS_PREV_HASH = "0000000000000000000000000000000000000000000000000000000000000000"


def resolve_default_ledger_db_path() -> str:
    """Resolve a writable SQLite path outside the read-only source package tree."""
    env_path = os.environ.get("COMPUTEMESH_MCP_LEDGER_DB_PATH", "").strip()
    if env_path:
        return env_path
    if sys.platform == "win32":
        return str(Path.home() / ".computemesh" / "mcp_ledger.db")

    for candidate_dir in (
        Path("/var/lib/computemesh"),
        Path(__file__).resolve().parents[3] / "data",
    ):
        if candidate_dir.is_dir() and os.access(candidate_dir, os.W_OK):
            return str(candidate_dir / "mcp_ledger.db")
    return str(Path.home() / ".computemesh" / "mcp_ledger.db")


class CompactLedger:
    """Manages the append-only cryptographic block chain and proof-of-execution receipts."""

    def __init__(self, db_path: str | None = None, auto_commit_batch_size: int = 50) -> None:
        self.db_path = db_path or resolve_default_ledger_db_path()
        parent_dir = os.path.dirname(os.path.abspath(self.db_path))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        self.auto_commit_batch_size = auto_commit_batch_size
        self._lock = threading.Lock()
        self._pending_receipts: list[ProofOfExecutionReceipt] = []
        self._init_db()
        self._ensure_genesis()

    @contextlib.contextmanager
    def _db_session(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._db_session() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS blocks (
                    block_index INTEGER PRIMARY KEY,
                    timestamp REAL NOT NULL,
                    prev_hash TEXT NOT NULL,
                    merkle_root TEXT NOT NULL,
                    receipt_count INTEGER NOT NULL,
                    receipt_leaf_hashes TEXT NOT NULL,
                    node_id TEXT NOT NULL,
                    block_hash TEXT NOT NULL UNIQUE
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS receipts (
                    receipt_id TEXT PRIMARY KEY,
                    timestamp REAL NOT NULL,
                    tool_name TEXT NOT NULL,
                    task_hash TEXT NOT NULL,
                    code_ast_hash TEXT NOT NULL,
                    inputs_hash TEXT NOT NULL,
                    outputs_hash TEXT NOT NULL,
                    elapsed_seconds REAL NOT NULL,
                    node_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    block_index INTEGER,
                    FOREIGN KEY(block_index) REFERENCES blocks(block_index)
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_receipts_block ON receipts(block_index)")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ledger_replay_nonces (
                    peer_id TEXT NOT NULL,
                    nonce TEXT NOT NULL,
                    expires_at REAL NOT NULL,
                    PRIMARY KEY (peer_id, nonce)
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_replay_nonces_exp ON ledger_replay_nonces(expires_at)")

    def _ensure_genesis(self) -> None:
        with self._lock, self._db_session() as conn:
                cur = conn.cursor()
                cur.execute("SELECT COUNT(*) FROM blocks")
                count = cur.fetchone()[0]
                if count == 0:
                    genesis_receipt = ProofOfExecutionReceipt(
                        receipt_id="poe_genesis_anchor_00000000",
                        timestamp=1700000000.0,
                        tool_name="genesis_init",
                        task_hash=sha256_hash("ComputeMesh Cryptographic Ledger Genesis Anchor"),
                        code_ast_hash=sha256_hash("genesis"),
                        inputs_hash=sha256_hash(json.dumps({"genesis": True}, sort_keys=True)),
                        outputs_hash=sha256_hash(json.dumps({"status": "genesis_active"}, sort_keys=True)),
                        elapsed_seconds=0.0,
                        node_id="genesis_root",
                        status="genesis_active",
                        block_index=0,
                    )
                    leaf_hash = genesis_receipt.compute_leaf_hash()
                    tree = MerkleTree([leaf_hash])
                    genesis_block = LedgerBlock(
                        index=0,
                        timestamp=1700000000.0,
                        prev_hash=GENESIS_PREV_HASH,
                        merkle_root=tree.root,
                        receipt_count=1,
                        receipt_leaf_hashes=[leaf_hash],
                        node_id="genesis_root",
                        block_hash=LedgerBlock.compute_block_hash(0, 1700000000.0, GENESIS_PREV_HASH, tree.root, 1, "genesis_root"),
                    )
                    self._write_block_and_receipts(conn, genesis_block, [genesis_receipt])
                    logger.info(f"Initialized ComputeMesh Genesis Block: {genesis_block.block_hash[:16]}")

    def _write_block_and_receipts(
        self,
        conn: sqlite3.Connection,
        block: LedgerBlock,
        receipts: list[ProofOfExecutionReceipt],
    ) -> None:
        conn.execute(
            """
            INSERT INTO blocks (
                block_index, timestamp, prev_hash, merkle_root, receipt_count,
                receipt_leaf_hashes, node_id, block_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                block.index,
                block.timestamp,
                block.prev_hash,
                block.merkle_root,
                block.receipt_count,
                json.dumps(block.receipt_leaf_hashes),
                block.node_id,
                block.block_hash,
            ),
        )
        for r in receipts:
            conn.execute(
                """
                INSERT INTO receipts (
                    receipt_id, timestamp, tool_name, task_hash, code_ast_hash,
                    inputs_hash, outputs_hash, elapsed_seconds, node_id, status, block_index
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    r.receipt_id,
                    r.timestamp,
                    r.tool_name,
                    r.task_hash,
                    r.code_ast_hash,
                    r.inputs_hash,
                    r.outputs_hash,
                    r.elapsed_seconds,
                    r.node_id,
                    r.status,
                    block.index,
                ),
            )

    def record_execution(
        self,
        tool_name: str,
        task_description: str,
        code: str,
        inputs: dict[str, Any],
        outputs: dict[str, Any],
        elapsed_seconds: float,
        node_id: str = "node_mesh_primary",
        status: str = "verified_success",
        force_commit: bool = False,
    ) -> ProofOfExecutionReceipt:
        """Records a new execution job and triggers batch commit if threshold is met."""
        receipt = ProofOfExecutionReceipt.create(
            tool_name=tool_name,
            task_description=task_description,
            code=code,
            inputs=inputs,
            outputs=outputs,
            elapsed_seconds=elapsed_seconds,
            node_id=node_id,
            status=status,
        )

        with self._lock:
            self._pending_receipts.append(receipt)
            if len(self._pending_receipts) >= self.auto_commit_batch_size or force_commit:
                self._commit_pending_batch_locked()

        return receipt

    def commit_block(self, node_id: str = "node_mesh_primary") -> LedgerBlock | None:
        """Manually seals all pending execution receipts into a new block."""
        with self._lock:
            return self._commit_pending_batch_locked(node_id=node_id)

    def _commit_pending_batch_locked(self, node_id: str = "node_mesh_primary") -> LedgerBlock | None:
        if not self._pending_receipts:
            return None

        receipts_to_commit = list(self._pending_receipts)
        self._pending_receipts.clear()

        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute("SELECT block_index, block_hash FROM blocks ORDER BY block_index DESC LIMIT 1")
            row = cur.fetchone()
            last_index = row[0] if row else -1
            last_hash = row[1] if row else GENESIS_PREV_HASH

            new_block = LedgerBlock.create(
                index=last_index + 1,
                prev_hash=last_hash,
                receipts=receipts_to_commit,
                node_id=node_id,
            )
            self._write_block_and_receipts(conn, new_block, receipts_to_commit)
            logger.info(f"Committed Ledger Block #{new_block.index} ({len(receipts_to_commit)} receipts, hash: {new_block.block_hash[:16]})")
            return new_block

    def get_receipt(self, receipt_id: str) -> dict[str, Any] | None:
        """Retrieves a receipt and its associated Merkle proof."""
        with self._lock:
            for pending in self._pending_receipts:
                if pending.receipt_id == receipt_id:
                    return {
                        "receipt": pending.to_dict(),
                        "block": None,
                        "merkle_proof": None,
                        "is_confirmed": False,
                    }

        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT receipt_id, timestamp, tool_name, task_hash, code_ast_hash,
                       inputs_hash, outputs_hash, elapsed_seconds, node_id, status, block_index
                FROM receipts WHERE receipt_id = ?
                """,
                (receipt_id,),
            )
            row = cur.fetchone()
            if not row:
                return None

            receipt = ProofOfExecutionReceipt(
                receipt_id=row[0],
                timestamp=row[1],
                tool_name=row[2],
                task_hash=row[3],
                code_ast_hash=row[4],
                inputs_hash=row[5],
                outputs_hash=row[6],
                elapsed_seconds=row[7],
                node_id=row[8],
                status=row[9],
                block_index=row[10],
            )

            if receipt.block_index is None:
                return {
                    "receipt": receipt.to_dict(),
                    "block": None,
                    "merkle_proof": None,
                    "is_confirmed": False,
                }

            cur.execute(
                """
                SELECT block_index, timestamp, prev_hash, merkle_root, receipt_count,
                       receipt_leaf_hashes, node_id, block_hash
                FROM blocks WHERE block_index = ?
                """,
                (receipt.block_index,),
            )
            b_row = cur.fetchone()
            if not b_row:
                return {"receipt": receipt.to_dict(), "is_confirmed": False}

            block = LedgerBlock(
                index=b_row[0],
                timestamp=b_row[1],
                prev_hash=b_row[2],
                merkle_root=b_row[3],
                receipt_count=b_row[4],
                receipt_leaf_hashes=json.loads(b_row[5]),
                node_id=b_row[6],
                block_hash=b_row[7],
            )

            # Generate Merkle Proof
            leaf_hash = receipt.compute_leaf_hash()
            proof = None
            if leaf_hash in block.receipt_leaf_hashes:
                leaf_idx = block.receipt_leaf_hashes.index(leaf_hash)
                tree = MerkleTree(block.receipt_leaf_hashes)
                proof = tree.get_proof(leaf_idx)

            return {
                "receipt": receipt.to_dict(),
                "block": block.to_dict(),
                "merkle_proof": proof,
                "is_confirmed": True,
            }

    def verify_chain_integrity(self) -> tuple[bool, str | None]:
        """Verifies full cryptographic continuity of all blocks from Genesis to Head."""
        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute("SELECT block_index, timestamp, prev_hash, merkle_root, receipt_count, receipt_leaf_hashes, node_id, block_hash FROM blocks ORDER BY block_index ASC")
            rows = cur.fetchall()

            if not rows:
                return False, "Ledger ist leer (Kein Genesis Block vorhanden)."

            expected_prev = GENESIS_PREV_HASH
            for row in rows:
                block = LedgerBlock(
                    index=row[0],
                    timestamp=row[1],
                    prev_hash=row[2],
                    merkle_root=row[3],
                    receipt_count=row[4],
                    receipt_leaf_hashes=json.loads(row[5]),
                    node_id=row[6],
                    block_hash=row[7],
                )
                if not block.verify_integrity(expected_prev):
                    return False, f"Block #{block.index} ({block.block_hash[:16]}) ist korrupt oder manipuliert!"

                # Verify Merkle Root matches leaf hashes
                tree = MerkleTree(block.receipt_leaf_hashes)
                if tree.root != block.merkle_root:
                    return False, f"Merkle-Root in Block #{block.index} stimmt nicht mit Leaf-Hashes überein."

                expected_prev = block.block_hash

            return True, None

    def get_blocks_slice(self, offset: int = 0, limit: int = 20) -> list[dict[str, Any]]:
        """Returns a paginated list of blocks (ordered newest first)."""
        safe_limit = max(1, min(100, limit))
        safe_offset = max(0, offset)
        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT block_index, timestamp, prev_hash, merkle_root, receipt_count,
                       receipt_leaf_hashes, node_id, block_hash
                FROM blocks
                ORDER BY block_index DESC
                LIMIT ? OFFSET ?
                """,
                (safe_limit, safe_offset),
            )
            rows = cur.fetchall()
            blocks = []
            for r in rows:
                b = LedgerBlock(
                    index=r[0],
                    timestamp=r[1],
                    prev_hash=r[2],
                    merkle_root=r[3],
                    receipt_count=r[4],
                    receipt_leaf_hashes=json.loads(r[5]),
                    node_id=r[6],
                    block_hash=r[7],
                )
                blocks.append(b.to_dict())
            return blocks

    def get_block_by_index(self, block_index: int, include_receipts: bool = True) -> dict[str, Any] | None:
        """Returns full block details and optionally all contained receipts."""
        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT block_index, timestamp, prev_hash, merkle_root, receipt_count,
                       receipt_leaf_hashes, node_id, block_hash
                FROM blocks WHERE block_index = ?
                """,
                (block_index,),
            )
            b_row = cur.fetchone()
            if not b_row:
                return None

            block = LedgerBlock(
                index=b_row[0],
                timestamp=b_row[1],
                prev_hash=b_row[2],
                merkle_root=b_row[3],
                receipt_count=b_row[4],
                receipt_leaf_hashes=json.loads(b_row[5]),
                node_id=b_row[6],
                block_hash=b_row[7],
            )
            data = block.to_dict()

            if include_receipts:
                cur.execute(
                    """
                    SELECT receipt_id, timestamp, tool_name, task_hash, code_ast_hash,
                           inputs_hash, outputs_hash, elapsed_seconds, node_id, status, block_index
                    FROM receipts WHERE block_index = ?
                    ORDER BY timestamp ASC
                    """,
                    (block_index,),
                )
                r_rows = cur.fetchall()
                receipts = []
                for r in r_rows:
                    receipts.append({
                        "receipt_id": r[0],
                        "timestamp": r[1],
                        "tool_name": r[2],
                        "task_hash": r[3],
                        "code_ast_hash": r[4],
                        "inputs_hash": r[5],
                        "outputs_hash": r[6],
                        "elapsed_seconds": r[7],
                        "node_id": r[8],
                        "status": r[9],
                        "block_index": r[10],
                    })
                data["receipts"] = receipts

            return data

    def consume_replay_nonce(self, peer_id: str, nonce: str, expires_at: float, now: float) -> bool:
        """Atomically record a verified request nonce. Returns False if replayed."""
        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=10.0, isolation_level=None)
            try:
                conn.execute("PRAGMA foreign_keys=ON")
                conn.execute("PRAGMA journal_mode=WAL")
                conn.execute("BEGIN IMMEDIATE")
                conn.execute("DELETE FROM ledger_replay_nonces WHERE expires_at < ?", (float(now),))
                try:
                    conn.execute(
                        "INSERT INTO ledger_replay_nonces (peer_id, nonce, expires_at) VALUES (?, ?, ?)",
                        (peer_id, nonce, float(expires_at)),
                    )
                except sqlite3.IntegrityError:
                    conn.execute("ROLLBACK")
                    return False
                conn.execute("COMMIT")
                return True
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                raise
            finally:
                conn.close()

    def ingest_remote_block_atomic(
        self,
        block: LedgerBlock,
        receipts: list[ProofOfExecutionReceipt],
    ) -> tuple[bool, str]:
        """Atomically validates chain linkage, block/receipt conflict absence, and writes in one transaction."""
        if block.index < 0:
            return False, "Ungültiger Block-Index (< 0)."
        if block.receipt_count != len(receipts):
            return (
                False,
                f"Receipt-Anzahl Diskrepanz: Header meldet {block.receipt_count}, erhalten {len(receipts)}.",
            )
        if len(block.receipt_leaf_hashes) != len(receipts):
            return False, "Anzahl der Receipt-Leaf-Hashes stimmt nicht mit Receipts überein."

        seen_ids: set[str] = set()
        for r in receipts:
            rid = str(r.receipt_id or "").strip()
            if not rid:
                return False, "Receipt ohne gültige receipt_id abgelehnt."
            if rid in seen_ids:
                return False, f"Konflikt: Doppelte receipt_id '{rid}' innerhalb von Block #{block.index}."
            seen_ids.add(rid)
            if r.block_index is not None and int(r.block_index) != block.index:
                return (
                    False,
                    f"Receipt '{rid}' verweist auf abweichenden Block #{r.block_index} (erwartet #{block.index}).",
                )

        with self._lock:
            conn = sqlite3.connect(self.db_path, timeout=10.0, isolation_level=None)
            try:
                conn.execute("PRAGMA foreign_keys=ON")
                conn.execute("PRAGMA journal_mode=WAL")
                conn.execute("PRAGMA synchronous=NORMAL")
                conn.execute("BEGIN IMMEDIATE")
                cur = conn.cursor()

                cur.execute(
                    "SELECT block_hash FROM blocks WHERE block_index = ?",
                    (block.index,),
                )
                existing_row = cur.fetchone()
                if existing_row is not None:
                    conn.execute("ROLLBACK")
                    if existing_row[0] == block.block_hash:
                        return True, f"Block #{block.index} existiert bereits und ist identisch."
                    return False, f"Konflikt: Lokaler Block #{block.index} hat abweichenden Hash."

                if block.index > 0:
                    cur.execute(
                        "SELECT block_hash FROM blocks WHERE block_index = ?",
                        (block.index - 1,),
                    )
                    prev_row = cur.fetchone()
                    if prev_row is None:
                        conn.execute("ROLLBACK")
                        return False, f"Fehlender Vorgänger-Block #{block.index - 1}. Synchronisation erforderlich."
                    if prev_row[0] != block.prev_hash:
                        conn.execute("ROLLBACK")
                        return False, f"Ungültiger prev_hash in Block #{block.index}. Vorgänger-Hash stimmt nicht überein."
                else:
                    if block.prev_hash != GENESIS_PREV_HASH:
                        conn.execute("ROLLBACK")
                        return False, "Genesis Block hat ungültigen prev_hash."

                if seen_ids:
                    id_list = list(seen_ids)
                    for start in range(0, len(id_list), 500):
                        batch = id_list[start : start + 500]
                        placeholders = ",".join("?" for _ in batch)
                        cur.execute(
                            f"SELECT receipt_id, block_index FROM receipts WHERE receipt_id IN ({placeholders})",
                            tuple(batch),
                        )
                        conflict_row = cur.fetchone()
                        if conflict_row is not None:
                            conn.execute("ROLLBACK")
                            return (
                                False,
                                f"Konflikt: Receipt '{conflict_row[0]}' existiert bereits in Block #{conflict_row[1]} und darf nicht überschrieben werden.",
                            )

                try:
                    self._write_block_and_receipts(conn, block, receipts)
                except sqlite3.IntegrityError as exc:
                    conn.execute("ROLLBACK")
                    return False, f"Integritätskonflikt beim Schreiben von Block #{block.index}: {exc}"

                conn.execute("COMMIT")
                return True, f"Block #{block.index} erfolgreich verifiziert und synchronisiert."
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
                raise
            finally:
                conn.close()

    def ingest_block_direct(self, block: LedgerBlock, receipts: list[ProofOfExecutionReceipt]) -> bool:
        """Atomically writes a validated remote block and its receipts without overwriting existing entries."""
        ok, msg = self.ingest_remote_block_atomic(block, receipts)
        if not ok:
            raise sqlite3.IntegrityError(msg)
        return True

    def get_stats(self) -> dict[str, Any]:
        """Returns high-level statistics for fleet monitoring and health checks."""
        with self._db_session() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), MAX(block_index) FROM blocks")
            b_count, max_idx = cur.fetchone()
            cur.execute("SELECT COUNT(*) FROM receipts")
            r_count = cur.fetchone()[0]

            is_valid, err = self.verify_chain_integrity()
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

            return {
                "block_height": max_idx if max_idx is not None else 0,
                "total_blocks": b_count or 0,
                "total_receipts": r_count or 0,
                "pending_receipts": len(self._pending_receipts),
                "is_chain_valid": is_valid,
                "integrity_error": err,
                "db_size_kb": round(db_size / 1024, 2),
            }


_global_ledger: CompactLedger | None = None


def get_compact_ledger() -> CompactLedger:
    """Returns singleton instance of the ComputeMesh Compact Ledger."""
    global _global_ledger
    if _global_ledger is None:
        _global_ledger = CompactLedger()
    return _global_ledger
