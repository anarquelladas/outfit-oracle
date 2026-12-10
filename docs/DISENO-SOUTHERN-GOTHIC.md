# Outfit Oracle · plan de diseno Southern Gothic

Direccion de arte. Solo plan, sin codigo. La web esta en ingles.
Principio: el armario y el cajon del Studio son el protagonista. Todo lo demas es marco, silencio y aire.
Reglas heredadas de Arcana Sacra: fotos/grabados reales en alto contraste tipo sello; nada de SVG dibujado a mano; sin dorados, brillitos ni estrellitas; unico acento rojo (#6e1420 / #9a2133); pocas piezas y grandes.

## 0. Idea rectora
"Una capilla de madera en el desierto, vista de noche". Tres capas, de mas silenciosa a mas presente:
1. Fondo: textura de tabla de madera oscura casi negra (la del armario, desaturada) en `.sky`, opacidad 6-8%.
2. Margenes: columnas laterales con UNA pieza grande por lado (escritorio >= 1280px).
3. Marcos: encaje como borde/esquinas de paneles y separadores finos.
Nada de esto es interactivo salvo lo que ya lo sea; todo `pointer-events:none`, `aria-hidden`.

## 1. Donde va cada cosa, por pestana
Contenedor comun: un componente `Margins` (fijo, `position: fixed`, z-index bajo `main`, por encima de `.sky`), con dos columnas de ancho `calc((100vw - 1320px) / 2)` (main.wide) o `calc((100vw - 1100px) / 2)`. Si la columna mide < 150px no se pinta. Por debajo de 1100px de ancho: oculto todo salvo el encaje de paneles y el separador (ver movil).

- **Login / welcome** (`.welcome`, `.auth`): es la unica pantalla con "portada". Iglesia de madera en el desierto grande, centrada y baja, como horizonte detras del formulario (ancho ~560px, opacidad 35%, cortada por el borde inferior con degradado a --bg). Crucifijo pequeno encima del `.tagline` como sello. Dos esquinas de encaje en `.auth` (arriba-izq, abajo-der). Margenes laterales: herradura a la izquierda, calavera de vaca a la derecha, pequenas y bajas (no mas de 160px), rojo solo en un sello de lacre bajo el titulo.
- **Closet**: margen izquierdo = rosario colgando desde la cabecera (alto ~420px, opacidad 30%). Margen derecho = tabla de ex-votos/milagros (3 milagros apilados, corazon, mano, pie) verticales. Esquinas de encaje en cada `.panel`. `.grid` y `.card` intactos; solo un borde interior de 1px mas fino en las cards, sin adorno.
- **Studio**: MINIMO. El armario ya llena el centro. Solo: (a) fondo de tabla de madera en `.sky` mas oscurecido, (b) una sola pieza en el margen derecho al nivel de la barra de herramientas: la iglesia de madera en silueta, pequena (200px alto, opacidad 25%), nunca solapando `.stage-col` ni `.drawer-panel` (fijo a la izquierda) ni `.drawer-glow`. Margen izquierdo VACIO (alli sale el cajon). Sin encaje en el escenario ni en `.stage-wrap`. Si el viewport < 1500px no se pinta nada.
- **Looks**: margen izquierdo = manos orantes (Durero, PD); derecho = sombrero + espuelas en tinta, mas bajo. Encaje en las esquinas de `.card` de cada look SOLO al hover (opacidad 0 -> .6), para no ensuciar la rejilla.
- **Planner**: margen derecho ocupado por `.plan` (230px de lateral) asi que decoracion solo a la izquierda: corazon sagrado + calendario no. Encaje horizontal fino como separador bajo `h2` y entre semana/leyenda. `.cal` y `.day` sin tocar (densidad alta, legibilidad primero).
- **Cabecera** (`header`): filete de encaje de 14px de alto, repetido en horizontal, bajo la linea de pestanas, opacidad 40%. Sin tocar `h1` (Billa Mount) ni `.plaque`.
- **Pie** (nuevo, discreto): tabla de madera fina + creditos de imagenes (obligatorios CC BY) en Cormorant SC pequeno, con herradura central.
- **Movil (< 700px)**: se ocultan Margins, iglesia, objetos laterales y cualquier cosa con altura. Se conserva solo: fondo de madera .sky, filete de encaje en cabecera y esquinas de panel (si miden <= 18px). Login movil: la iglesia pasa a banda de 120px bajo el formulario.

## 2. Lista cerrada de 10 motivos
Todo por buscar y verificar licencia antes de usar (license-auditor). Resultados de museo (Met, Art Institute) bloquean navegador automatizado: bajar a mano o via Wikimedia Commons.

1. Iglesia de madera en el desierto: fotos de iglesias de adobe/madera de Nuevo Mexico (Library of Congress HABS/HAER, PD; Wikimedia Commons, buscar "Chapel New Mexico" con CC0/PD/CC BY). Alternativa: Dorothea Lange / Farm Security Administration (LoC, sin restricciones conocidas) para iglesias de madera en tierra llana.
2. Encaje antiguo: Met Open Access (CC0), coleccion de encajes; o Wikimedia "Lace" PD. Se usa como banda recortada y esquina, no como relleno.
3. Crucifijo: Met / Walters (CC0/PD), crucifijo de madera o ex-voto. Uno solo.
4. Rosario: Met CC0 (rosarios de cuentas); colgando.
5. Corazon sagrado (Sagrado Corazon): estampa popular PD en Wikimedia / Wellcome (CC BY 4.0).
6. Milagros / ex-votos: Met CC0 (milagros de plata mexicanos: corazon, mano, pie, ojo). Foto de objeto recortada.
7. Manos orantes: Durero *Betende Haende* (PD, Wikimedia).
8. Herradura: foto de herradura (Wikimedia PD/CC0), tamano pequeno, simbolo de suerte, no cliche western.
9. Calavera de vaca: foto Wikimedia (CC0/CC BY), recortada; evoca Georgia O'Keeffe sin copiarla.
10. Espuela antigua o bota/sombrero: Met CC0 (espuelas de vaquero siglo XIX) o Smithsonian Open Access (CC0).
Opcional 11: tabla de madera: textura propia generada con `textures.py` a partir de una foto de tabla desgastada (CC0).
No usar: revolver (violento, choca con el tono devocional), cactus (cliche de "desierto de postal"), nada de IA.

## 3. Tratamiento
- Pipeline: `contrast.py` / `lineart.py` de Arcana Sacra (GrabCut + alto contraste) para convertir cada foto a webp en tinta hueso (#e9dfc8) sobre transparente. Solo modo noche: Outfit Oracle no tiene modo dia.
- Dos tintas: hueso para casi todo; **rojo solo en 2 sitios**: el lacre del login y el corazon sagrado de Planner/Looks (multiplicado en #6e1420, nunca #9a2133 en grande). Nada mas en rojo.
- Tamano: laterales 140-240px de ancho, iglesia 360-560px; maximo UNA pieza por margen y por pestana (Studio: una en total).
- Opacidad: 25-40% en reposo; encaje 40%; nunca > 55%. Sin sombras brillantes. Un drop-shadow negro suave como el del armario.
- Grano: overlay de ruido a 4% sobre la pagina (ya existe vibra de papel en Arcana Sacra), sin animacion.
- Movimiento: ninguno, salvo los ex-votos del Closet que oscilan 2px al hover (opcional) y respetando `prefers-reduced-motion`.
- Aire: minimo 48px entre cualquier adorno y el borde de `main`.

## 4. Tipografia, botones, paneles
- Tipografia: ya correcta (Billa Mount titulos, Cormorant). Cambios: `h2` mantiene Cormorant SC; anadir un filete de encaje 8px bajo cada `h2` de `.panel`. Subir el contraste de `.small`/`--ink-dim` de #a69c86 a ~#b3a990 (AA sobre #171511).
- Paneles (`.panel`): fondo `rgba(0,0,0,.28)` -> `rgba(8,6,5,.55)` con textura de madera interior 4%; borde 1px `--line` + esquinas de encaje de 28px (imagen unica rotada con CSS 4 veces, `background-image` multiple, sin SVG). Sin esquinas en `.day` ni `.card`.
- Botones: `button` mantiene forma rectangular. Anadir borde doble fino (1px --line + 1px interior a 3px de separacion, `outline`/`box-shadow`) como moldura de madera. `button.primary` mantiene sangre. No cambiar tamanos de area clicable.
- Modal/`.pop`: esquinas de encaje y un crucifijo pequeno en la cabecera; fondo `--bg-2`.
- Login: input con subrayado en lugar de caja? NO: mantener cajas (legibilidad), solo mas moldura.
- No tocar: `.stage-wrap`, `.wardrobe`, `.drawer`, `.canvas-tools`, `.piece-tools`, `.tray`.

## 5. Orden de implementacion (ramas pequenas desde develop)
1. `feat/sg-1-fondo-madera`: textura de tabla en `.sky` + grano. Captura Studio antes/despues (no debe competir con el armario).
2. `feat/sg-2-imagenes`: buscar, auditar licencia, convertir los 10 motivos con los scripts; carpeta `frontend/public/deco/`; creditos en README.
3. `feat/sg-3-encaje-paneles`: filete de cabecera, esquinas de `.panel`, separadores bajo `h2`.
4. `feat/sg-4-login`: iglesia + crucifijo + lacre rojo en welcome.
5. `feat/sg-5-margenes`: componente `Margins` con las piezas de Closet, Looks y Planner; Studio al final con la sola iglesia.
6. `feat/sg-6-botones-pie`: moldura de botones, pie con creditos.
7. QA: capturas 1440x900, 1920x1080 y 390x844 de cada pestana + login; comprobar que no hay overflow horizontal ni solape con `.drawer-panel`.
Cada paso se revisa por separado: Ann aprueba el fondo y el login antes de seguir.

## Riesgos
- **Studio se ensucia**: lo mas probable. Mitigacion: Studio recibe solo el fondo y una iglesia que desaparece < 1500px.
- **Parecer pastiche western / "de IA"**: por eso se descartan revolver y cactus y se limita lo cowboy a 3 piezas pequenas.
- **Licencias**: fotos de museo y LoC con credito; Wellcome es CC BY 4.0 (credito obligatorio); no usar fotos con derechos de imagen de personas.
- **Rendimiento**: 10 webp. Limitar a < 60 KB cada uno, `loading="lazy"`.
- **Solape con elementos fijos** (`.drawer-glow`, `.waking`, `.drawer-panel`): Margins debe quedar por debajo de z-index 25.
- **Densidad en Planner**: sin decoracion a la derecha.
- Ann tiene rechazados dorados y vectoriales: no introducir ni "filetes de oro" ni ornamentos dibujados; el encaje debe ser siempre foto recortada.
