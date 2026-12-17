## Terminologie

| ![](/links/Eracom_Typotheque_Graphics_v5_terminology.gif) |
| :-------------------------------------------------------: |
|                       Terminologie                        |

### Typothèque
Une typothèque est une collection organisée de **polices**.

### Police
Une police désigne un **ensemble de fontes** (un dossier de fontes) qui partagent une identité commune (« le même squelette »). Une police inclut toutes les variations possibles (gras, italique, etc.) d’une même **famille** de fontes.

### Fonte
Une fonte désigne **l’ensemble des glyphes** (contenu dans un fichier) correspondant aux mêmes caractéristiques (de style) au sein d’une même police (on peut aussi parler d’un caractère). Par exemple, la police « Times », inclut notamment les fontes « Times Regular », « Times Bold », ou « Times Italic ».

### Glyphe
Un glyphe est **un signe typographique** (un symbole). Cela peut inclure non seulement les lettres et les chiffres, mais aussi les accents, les ligatures (comme « fi » ou « fl »), et d’autres symboles.

### Script
Un scripts fait référence à **un système d’écriture** (une langue) que l’on peut utiliser avec une certaine police **en fonction des glyphes** présents au sein de celle-ci (on parle alors de son « character set »). Par exemple, une police peut prendre en charge plusieurs scripts, comme le latin, le cyrillique, l’arabe ou le chinois.

## Licenses

::: Engagement
Chaque utilisateur.rice s’engage à s'informer sur les conditions spécifiques de license propres à chaque police qu'il.elle utilise.
:::

Le type de license est toujours spécifié et précisé dans **l’EULA (End User License Agreement)**. C’est un contrat qui définit les conditions d’utilisation des police par l’utilisateur.rice final. Il précise ce que l’utilisateur est **autorisé** à faire (comme installer la police sur un nombre limité d’ordinateurs, l’utiliser pour des projets imprimés ou web) et ce qui est **interdit** (comme redistribuer, modifier, ou copier les polices).

### Propriétaire
Une licence propriétaire est un contrat qui accorde à l’utilisateur.rice le **droit d’utiliser une fonte, mais sans en posséder le code source ou les droits de modification et de redistribution**. Les restrictions sont souvent strictes: l’utilisateur.rice ne peut pas copier, modifier, ni partager le produit sans autorisation explicite.

### Libre
Une licence libre (open-source) **permet généralement à l’utilisateur.rice d’utiliser, copier, modifier et redistribuer une fonte, souvent de manière gratuite et sans restriction**. Elle garantit l’accès au code source et la liberté de l’adapter selon les besoins. Néamoins, il est toujours nécessaire d’aller vérifier ce qui est autorisé dans le contrat de license.


## Formats

| ![](/links/Eracom_Typotheque_Graphics_v421.jpg) |
| :---------------------------------------------: |
|                     Formats                     |

### Desktop
`OTF`, `TTF`
Les polices destinées à un usage desktop sont installées localement sur l’ordinateur d’un utilisateur et utilisées dans des logiciels comme les **applications de traitements de texte** (Word, Pages,…) et de mise en page (InDesign, Illustrator,…).

### Web
`WOFF`, `WOFF2`, `EOT`
Les polices destinées à un usage web sont compressées pour être utilisées directement **sur des sites internet** grâce à des langages comme le HTML et le CSS. Elles sont hébergées sur un serveur et chargées par le navigateur des utilisateurs lorsqu’ils visitent une page web.

### Variable
`OTF`, `TTF`, `WOFF`, `WOFF2`
Les polices variables sont une nouvelle technologie qui permet d’inclure **plusieurs styles (par ex., graisse, largeur, angle, etc.) dans un seul fichier de police**. Cela permet aux designers de créer des variations infinies entre des styles définis sans avoir à installer plusieurs fichiers de police distincts. Ce format de police peut être utilisé pour de la mise en page, du développement web ou encore de l’animation vidéo.

### Arborescence

Chaque famille de la typothèque contient un dossier par format, uniquement si des fichiers de ce format existent :

```
Famille
├── Desktop    OTF, TTF statiques
├── Web        WOFF, WOFF2, EOT
└── Variable   fontes variables (tous formats)
```

Les **hybrides** (superfamilles) ont un niveau de plus, la sous-famille :

```
Famille > Sous-famille > Desktop / Web / Variable
Fedra > Fedra Sans > Desktop
```

## Webfonts

Remplacer `MyFont` par le nom de votre fichier.

### Déclarer une fonte

```
@font-face {
  font-family: 'MyFont';
  src: url('MyFont.woff2') format('woff2’);
}
```

### Utiliser une fonte

```
body {
  font-family: 'MyFont', Fallback, sans-serif;
}
```

### Fonctionnalités opentype

```
/* synthax */
.class {
  font-variant-ligatures: common-ligatures;
  -moz-font-feature-settings: "liga", "clig";
  -webkit-font-feature-settings: "liga", "clig";
  font-feature-settings: "liga", "clig";
}
```

```
/* use small-cap alternate glyphs */
.small-caps {
  font-feature-settings: "smcp" on;
}

/* convert both upper and lowercase to small caps (affects punctuation also) */
.all-small-caps {
  font-feature-settings: "c2sc", "smcp";
}

/* use zeros with a slash through them to differentiate from "O" */
.nice-zero {
  font-feature-settings: "zero";
}

/* enable historical forms */
.historical {
  font-feature-settings: "hist";
}

/* disable common ligatures, usually on by default */
.no-ligatures {
  font-feature-settings: "liga" 0;
}

/* enable tabular (monospaced) figures */
td.tabular {
  font-feature-settings: "tnum";
}

/* enable automatic fractions */
.fractions {
  font-feature-settings: "frac";
}

/* use the second available swash character */
.swash {
  font-feature-settings: "swsh" 2;
}

/* enable stylistic set 7 */
.fancy-style {
  font-family: Gabriola;
  font-feature-settings: "ss07";
}
```

### Fonctionnalités variable

```
/* synthax */
.class {
  font-variation-settings: "wght" 850, "wdth" 100, "ital" 1;
}
```

```
/* adjust the weight */
.weight {
  font-weight: 600;
}

/* adjust the width */
.width {
  font-stretch: 75%;
}

/* adjust the slant */
.slant {
  font-style: oblique 15deg;
}

/* animate font weight on hover */
.class:hover {
  transition: font-weight 0.3s ease;
  font-weight: 800;
}
```


## Assemblage

L’assemblage (InDesign, website, installation sur Figma) des fontes **n’est pas autorisé**: chaque utilisateur.rice peut ouvrir un fichier de design en **activant les polices requises dans sa propre typothèque**. En revanche, le transfert d’un fichier d’**export statique** est possible.

|       ![](/links/8_Package.gif)       |
| :-----------------------------------: |
| Possibilités de transfert de fichiers |


## Tags

Sur mac, les tags permettent de filtrer les fontes directement dans le Finder. Ils sont posés sur **chaque fichier de fonte** et sur **le dossier de chaque famille**. Les sous-dossiers (`Desktop`, `Web`, `Variable`) n’ont pas de tags. Sur windows, utilisez les filtres de la page Typothèque.

| Tag | Titre | Valeurs |
| :-- | :-- | :-- |
| `é_Cla_Hst` | Classification historique | 1_Incises / 2_Scriptes (2.1_Onciales, 2.2_Fractures, 2.3_Cursives) / 3_Sérifs (3.1_Humanes, 3.2_Garaldes, 3.3_Réales, 3.4_Didones) / 4_Slab-Sérifs (4.1_Mécanes, 4.2_Monospaces) / 5_Sans-Sérifs (5.1_Grotesques, 5.2_Humanistes, 5.3_Géométriques, 5.4_Néo-Grotesques) / 6_Expressives / 7_Hybrides / 8_Non-Latines |
| `é_Cla_Squ` | Classification anatomique : squelette | Dynamique / Statique / Géométrique |
| `é_Cla_Gra` | Classification anatomique : graisse | Contrasté / Linéaire |
| `é_Cla_Env` | Classification anatomique : enveloppe | Avec / Semi / Sans (empattements) |
| `é_For` | Format | Desktop / Web / Variable |
| `é_Lic` | Licence | Propriétaire / Libre |
| `é_Set` | Character set | Basic / Standard / Extended |
| `é_Fdr` | Fonderie | Nom de la fonderie, lu dans le fichier de fonte (ex. `é_Fdr_DutchTypeLibrary`). Pas de tag pour les fontes libres. |
| `é_OT` | Fonctionnalités OpenType | c2sc / case / frac / liga / lnum / onum / ordn / pnum / smcp / subs / sups / tnum / zero |
| `é_Typo` | Version de la typothèque | v4_0 |

### Classification anatomique

| Tag | Valeur | Description |
| :-- | :-- | :-- |
| `é_Cla_Squ` | Dynamique | Plume à bec large, axe diagonal, extrémités ouvertes. |
| `é_Cla_Squ` | Statique | Plume à bec pointu, axe vertical, extrémités fermées. |
| `é_Cla_Squ` | Géométrique | Construction modulaire. |
| `é_Cla_Gra` | Contrasté | Pleins et déliés marqués. |
| `é_Cla_Gra` | Linéaire | Épaisseur du trait constante. |
| `é_Cla_Env` | Avec / Semi / Sans | Avec, semi ou sans empattements (terminaisons). |

### Character set

| Tag | Valeur | Description |
| :-- | :-- | :-- |
| `é_Set` | Basic | Latin de base et Latin-1 (langues d’Europe de l’Ouest). |
| `é_Set` | Standard | En plus, Latin étendu A (langues d’Europe centrale et de l’Est). |
| `é_Set` | Extended | En plus, vietnamien, grec ou cyrillique. |

### Fonctionnalités OpenType

| Tag | Valeur | Description |
| :-- | :-- | :-- |
| `é_OT` | c2sc | Capitales en petites capitales |
| `é_OT` | case | Formes sensibles à la casse |
| `é_OT` | frac | Fractions |
| `é_OT` | liga | Ligatures standard |
| `é_OT` | lnum | Chiffres alignés |
| `é_OT` | onum | Chiffres elzéviriens |
| `é_OT` | ordn | Ordinaux |
| `é_OT` | pnum | Chiffres proportionnels |
| `é_OT` | smcp | Petites capitales |
| `é_OT` | subs | Indices |
| `é_OT` | sups | Exposants |
| `é_OT` | tnum | Chiffres tabulaires |
| `é_OT` | zero | Zéro barré |

|         ![](/links/7_Tags_Filter.gif)         |
| :-------------------------------------------: |
| Filtrer les fichiers de fontes grâce aux tags |
