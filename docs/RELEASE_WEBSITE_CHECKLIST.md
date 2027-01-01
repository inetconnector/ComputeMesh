# Verbindliche Checkliste für Releases und Website

Diese Checkliste gilt für Menschen und Entwicklungsagenten einschließlich
Jules und Antigravity. Vor jeder Veröffentlichung lesen. Der öffentliche
GitHub-Stand ist die Quelle für die Website. Eine lokale Änderung allein
ist keine Veröffentlichung.

## Änderungen und Versionen

1. Betroffene Produkte, Plattformen und Dateien ermitteln. Aktuellen
   Default-Branch, Tags, lokale Änderungen und im privaten Repository den
   Submodul-Pin prüfen. Fremde Änderungen erhalten.
2. Versionsnummern in Konfiguration, Android-Build und Release-Metadaten
   aufeinander abstimmen. Bei Änderungen an Runner, Diensten, Android,
   NodeOS oder Installer alle betroffenen Pakete und Images neu bauen.
   Quellstand, Build-Umgebung und Ergebnis je Artefakt festhalten.
3. Für jede ausgelieferte Variante eine buildbezogene SBOM erstellen oder
   aktualisieren. Direkte und transitive Abhängigkeiten sowie native und
   Betriebssystem-Komponenten soweit zutreffend erfassen. Unaufgelöste
   Komponenten und Ausnahmen dokumentieren. Eine Quellinventur allein
   belegt keinen ausgelieferten Inhalt.
4. Schwachstellen erneut prüfen. VEX nur für konkrete Produkte, Versionen
   oder Artefakthashes und einzelne Schwachstellen mit belegtem Status
   pflegen. Bei offenen Fragen `under_investigation` verwenden. Alte
   pauschale Aussagen, unbelegte Supportzusagen und falsche
   Konformitätsbehauptungen entfernen oder berichtigen.
5. Für alle Release-Dateien SHA-256 und Bytegröße aus den tatsächlichen
   Dateien berechnen. Android-Metadaten, NodeOS-Provenance und
   `portal/updates/version.json` müssen dieselben Artefakte und Versionen
   beschreiben. Das Manifest mit dem autorisierten Ed25519-Schlüssel
   signieren und gegen die gepinnten öffentlichen Schlüssel verifizieren.
   Keine Hashes oder Signaturen von Hand erfinden. Produktions-Android
   mit freigegebenem Zertifikat prüfen. Debug-Artefakte nie veröffentlichen.

Bei Google Play App Signing können Upload- und APK-Zertifikat verschieden
sein. `CM_ANDROID_EXPECTED_CERT_SHA256` bezeichnet das freigegebene
Upload-Zertifikat für das AAB. `CM_ANDROID_EXPECTED_APK_CERT_SHA256` bezeichnet
das freigegebene Zertifikat der direkt angebotenen APK. Bei verschiedenen
Zertifikaten muss `CM_ANDROID_PLAY_SIGNED_APK` auf das universelle,
von Play signierte APK desselben Releases zeigen. Der Builder prüft Paket,
Version, Zertifikate und DEX-/Native-Code gegen das AAB. Die Fingerprints
müssen anhand der autorisierten Zertifikate bestätigt werden. Passwörter
und private Schlüssel gehören weder in Git noch in Protokolle.
Das bisherige direkte APK wurde mit einem Android-Debug-Zertifikat signiert.
Es ist keine Vertrauensgrundlage für das Produktionszertifikat. Ein Wechsel
des APK-Zertifikats kann bestehende Direktinstallationen am Update hindern.

## Android-Signatur und NodeOS-Build

Für die Website-APK den vom Betreiber freigegebenen Android-Signierschlüssel
verwenden. Bei gleichem APK- und AAB-Zertifikat prüft der Builder beide gegen
die freigegebenen Fingerprints. Für Updates aus Google Play muss das APK-
Zertifikat mit dem tatsächlich von Play verwendeten App-Signing-Zertifikat
übereinstimmen. Ein übereinstimmendes Upload-Zertifikat allein belegt das
nicht. Bei getrennten Schlüsseln den geprüften, von Play signierten
Universal-APK-Export desselben Releases verwenden. Geheimnisse ausschließlich
über die geschützte Build-Umgebung zuführen.

Der vom Betreiber für den lokalen Upload und die direkte APK benannte
Schlüssel hat das öffentliche Zertifikat mit SHA-256
`649a7ec870a7d18e5af0af12f0ac63b27f15db864e28feca9da5fcf94ab8ec0f`.
Die lokalen AAB-/APK-Kandidaten und die archivierten APKs 1.2.191 bis 1.2.193
stimmen damit überein. Für die tatsächliche Play-Auslieferung ist die
Registrierung im Play Console gesondert zu prüfen. Niemals den privaten
Schlüssel oder das Passwort einchecken.

Unter Windows prüft `deploy\appliance\build_nodeos_with_sbom.bat --preflight`
die WSL-Voraussetzungen und den sauberen Quellstand. Ohne `--preflight`
erstellt der Aufruf ISO, IMG.XZ, Provenance und getrennte lokale
CycloneDX-Prüfkandidaten unter `scratch/nodeos-sbom-review-*`. Der Build
benötigt Linux-Rootrechte in WSL, Netz, ausreichend Platz und die in der
README genannten Werkzeuge. Er verwendet ein neues Linux-Arbeitsverzeichnis
und berührt bestehende Veröffentlichungen nicht. Die SBOMs erfassen Debian-
Pakete, lokale Python-Metadaten und den llama.cpp-Server im gemeinsamen
SquashFS. Bootkomponenten, weitere Partitionen und übrige nicht durch dpkg
erfasste Software bleiben gesondert zu prüfen. Die Kandidaten dürfen ohne
Vollständigkeitsprüfung und Release-Freigabe nicht veröffentlicht werden.

## SBOM-Erzeugung

Der Release-Builder erzeugt nach dem Build und vor der Signatur lokale
Prüfkandidaten unter `scratch/cra-sbom-review`. Er erfasst Windows,
Linux, APK, AAB, NodeOS-ISO, IMG und Runtime. Er bricht bei fehlenden
Eingaben oder widersprüchlicher Provenance ab. Die Kandidaten bleiben
als `review-only-candidate` markiert und dürfen nicht veröffentlicht werden.
Die Erzeugung belegt keine vollständige Abdeckung nativer Komponenten,
der Android-Codeoptimierung oder der NodeOS-Bootpartitionen.

Vor dem Build `python -m pip install -r tools/release/requirements-sbom.txt`
im Build-Environment ausführen. Für NodeOS wird ein ISO-fähiges `tar`
benötigt. Bei anderem Programmnamen `COMPUTEMESH_BSDTAR` setzen.
Auf Linux x86_64 eine isolierte Python-Umgebung mit
`python -m pip install --require-hashes --only-binary=:all: -r requirements-linux.lock`
installieren und darin `python -m pip check` sowie `python -m pip inspect`
ausführen. Die JSON-Ausgabe geschützt speichern und ihren absoluten Pfad
über `COMPUTEMESH_LINUX_PIP_INSPECT` übergeben. Die Inspection muss zur
Lockdatei des gebauten Linux-/NodeOS-Runtime-Archivs passen.

Die lokale Erzeugung kann auch einzeln mit
`python -m tools.release.build_cra_sboms --help` aufgerufen werden.
Mit `--manifest` wird ein vorhandenes signiertes Manifest geprüft.
Mit `--version` werden lokale, noch unsignierte Artefakte inventarisiert.
Nach fachlicher Prüfung die Inventare vervollständigen und die Freigabe
dokumentieren. Anschließend Suite- und Plattform-SBOMs gegen das signierte
Manifest prüfen. Die Kandidatenmarkierung allein zu entfernen ist keine
fachliche Prüfung.
Bei vollständigem Plattformumfang entsteht auch eine Suite-Kandidaten-SBOM.
Vor der Suite-Erstellung die SHA-256-Bindung jedes Plattformartefakts prüfen,
insbesondere für Linux und NodeOS-Runtime. Fehlt ein Hash, den Generator
korrigieren und die betroffenen Kandidaten neu erzeugen. Eine erfolgreiche
Schema-Prüfung belegt weder Vollständigkeit noch Release-Freigabe.
Nach Änderungen an den geprüften Plattform-SBOMs die Suite erneut aus ihren
exakten Bytes erzeugen. Dazu
`python -m tools.release.build_cra_sboms --manifest portal/updates/version.json --assemble-suite portal/sbom`
verwenden. Der Befehl erzeugt einen neuen Prüfkandidaten unter
`scratch/cra-sbom-review`. Das Release-Gate prüft die Hashes der
Plattform-SBOMs und Artefakte in der Suite.

## Prüfung und Reihenfolge

1. Alle betroffenen Tests und die verpflichtenden Portal-Gates aus
   `AGENTS.md` ausführen. Die dort vorgeschriebenen Prüfungen gelten auch
   vor jedem Commit. `portal/downloads.html` und
   `portal/downloads/index.html` müssen byte-identisch bleiben.
2. Ergebnisse, Hashes, Signaturprüfung, Einschränkungen und tatsächliche
   Testresultate in README, state.md und den Release-Belegen aktualisieren.
   Bei privatem Checkout die Portal-Spiegeldateien mit dem öffentlichen
   Stand abgleichen. Bei fehlenden Freigaben oder Artefakten NO-GO melden.
3. Die bestehende Build-Anforderung an einen sauberen Quell-Commit und
   die Pflicht zur Artefaktprüfung vor dem Commit auflösen, bevor ein
   Release begonnen wird. Falls der freigegebene Ablauf beides nicht
   erfüllt, anhalten und den Ablauf mit dem Betreiber klären. Keine Gates
   umgehen und keine Produktionsschlüssel automatisch erzeugen.
4. Freigegebenen öffentlichen Stand committen, danach den exakten
   Submodul-Commit im privaten Repository pinnen und committen. Beide
   Arbeitsbäume müssen vor Push und Deployment sauber sein. Freigegebene
   Commits und Versionstag zuerst zu GitHub pushen. Remote-Refs und
   Tag-Ziel mit dem geprüften Commit vergleichen.
5. Im sauberen Checkout des exakten Tags
   `python -m tools.release.verify_portal_bundle --repo-root . --tag vX.Y.Z`
   ausführen. Ein PASS belegt Manifest und Dateibytes im Prüfbereich des
   Werkzeugs. Geräteabnahme, Zertifikatsprüfung und Freigabe bleiben
   gesonderte Nachweise.
   `python -m tools.release.check_release_sbom --repo-root .` prüft
   zusätzlich die in Git geführten SBOMs für Windows, Linux, APK, AAB,
   NodeOS-ISO, IMG und Runtime gegen Version und Artefakthash. Die
   Suite-SBOM muss dieselbe Version tragen. Inhaltliche Vollständigkeit
   muss anhand der Builds gesondert geprüft werden. Der vorhandene
   Altbestand besteht dieses Gate noch nicht.
6. Erst nach ausdrücklicher Produktionsfreigabe den verifizierten
   GitHub-Tag über den standardisierten Deployment-Prozess veröffentlichen.
   Keine direkten Änderungen an HTML, CSS, JavaScript oder Backend auf
   dem Server. Vorher Rollback und Schutz bestehender Downloads prüfen.
7. Nach dem Deployment öffentliche Seiten, beide Sprachen, API-Health,
   Download-Links, Manifest-Signatur und ausgelieferte Artefakt-Hashes
   gegen den freigegebenen Stand prüfen. Ergebnisse und Commit/Tag im
   Handoff festhalten. Bei Abweichungen Deployment als fehlgeschlagen
   markieren und den freigegebenen Rollback-Ablauf verwenden.
   Der Sync ruft dazu `python -m tools.release.verify_live_downloads` auf.
   Die Prüfung liest alle signierten Downloads vollständig über HTTPS und
   vergleicht außerdem Manifest, SBOMs und VEX mit dem freigegebenen Stand.
   Dafür genügend Zeit und Bandbreite einplanen.

## Schutz bestehender Downloads

Der lokale Sync-Kandidat prüft vor der Änderung der Webroots die
vorhandenen Downloads und bricht bei abweichenden geschützten Dateien ab.
Er behält vorhandene Dateien und aktualisiert nur ausdrücklich gelistete
Metadaten. Neue Release-Dateien dürfen hinzukommen. Für geänderte
Installer mit gleichem Namen muss der autorisierte Artefaktprozess die
Vorgängerversion erhalten und die freigegebenen Bytes vorab bereitstellen.
Der lokale Test ersetzt keine Prüfung des tatsächlichen Hosts oder eine
Produktionsfreigabe. Frühere Sync-Versionen verwendeten `rsync --delete`
und dürfen dafür nicht eingesetzt werden.
