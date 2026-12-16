Remplacer _MyFont_ par le nom de votre fichier.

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
