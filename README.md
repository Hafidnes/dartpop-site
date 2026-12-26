# Dartpop 2.0 · site statique

Le dépôt contient 16 éditions de la page commerciale, de l’aide et de la politique de confidentialité. Le français de France est à la racine. Le sélecteur conserve la rubrique. La politique à la racine reste bilingue, y compris les liens historiques vers #fr et #en. L’outil indépendant Checkout 501 conserve ses trois langues, français, anglais et néerlandais.

## Préparation du 26 décembre 2026

Ces pages décrivent CounterDart 2.0.0, build 12. La 2.0 est présentée en aperçu. Quand la 2.0 sera disponible sur l’App Store, retirer le bandeau de version et la mention d’aperçu dans build.py puis régénérer les pages. Le texte de la politique 1.7.2 est conservé dans _tools/policy-1.7.2.json et reste accessible dans les pages de confidentialité. Les URL cibles sont regroupées dans [_tools/urls.csv](_tools/urls.csv). Le fichier ne modifie aucun service distant.

- Les textes produit et les accroches proviennent de la fiche 2.0.0 du projet CounterDart, dans AppStoreAssets/2.0.0/Fiche-App-Store. Les libellés de réglages et de restauration viennent des fichiers Localizable.strings. Le prix est laissé au Store.
- Les 192 JPEG de assets/v2 proviennent des 192 PNG de screenshots, convertis avec sips à 1 560 px de hauteur, qualité 87. Les cadres et îlots des iPhone figurent déjà dans ces sources. L’icône vient de preview/icon.png. Les anciens dossiers shots et live ne servent plus aux pages.
- La politique est fondée sur DartpopStore, DeviceSyncService, TelemetryAndConsentService, StoreKitManager et les vues de réglages. PostHog UE nécessite un accord. Sentry UE est actif par défaut et peut être coupé séparément. Comme tout diagnostic embarqué, il ne permet pas de confirmer tous les arrêts imposés par iOS. Le site ne charge aucun de ces SDK.
- Les durées exactes de conservation des prestataires ne sont pas attestées par le code. Les traductions n’ont pas fait l’objet d’une validation juridique ni d’une relecture indépendante par des locuteurs natifs.

## Maintenance

Modifier les sources dans _tools plutôt que les fichiers index.html générés. Les données produit, les libellés et les huit sections de politique par langue sont respectivement dans product.json, ui.json et privacy.json. Les ancres historiques sont dans legacy.json et build.py. Les styles et interactions sont dans assets/site.css et assets/site.js.

Depuis la racine du dépôt, avec Python 3.9 ou plus récent, lancer successivement

    python3 _tools/build.py
    python3 _tools/check.py
    python3 -m http.server 8742 --bind 127.0.0.1

[Aperçu local](http://127.0.0.1:8742/). Les trois anciens scripts de génération appellent désormais le même générateur. Le contrôle statique vérifie les liens, les ancres, le plan du site et la présence des captures.

## Vérifications locales

Chrome, Playwright et axe-core ont servi à tester les 48 pages aux largeurs 320, 390, 640, 900 et 1 280 px. Les analyses automatiques d’accessibilité ont porté sur les versions claire à 1 280 px et sombre à 390 px. Les essais couvrent aussi la démo, les deux galeries, le changement de langue, les liens du calculateur et l’ancienne ancre anglaise. Ces tests ne remplacent pas un essai Safari sur appareil ni une revue complète au lecteur d’écran.
