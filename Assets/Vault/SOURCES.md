# Sources of the vault, the props and the sky

Everything in `Assets/Vault`, `Assets/Props` and `Assets/Sky` and the shaders `Shaders/Level*` was made for this game. No model, texture or picture of anybody else is in it.

- **Geometry** (areas, props, collision): original, written as code in `Scripts/Support/Vault/`. Blender only bakes the occlusion and does the voxel work of the statues.
- **Pictures**: made with an AI image generator on 2026-12-28 (`Meadow` and `Plants` on 2026-12-29, `Hewn` on 2027-01-01) from the prompts below. `textures.py`, `sculpt_sources.py` and `sky.py` turn them into tileable albedo maps, normal and mask maps, heights and panoramas.
- `Noise.png` and `Ripples_n.png`: computed in `textures.py`. `Rope`: computed in `rope.py`.
- The raw pictures are not in the repository. The finished maps are, and so are the heights of the reliefs and statues (`Scripts/Support/Vault/Heights/`), so that every model can be built again without them.

## Tools and models

None of these is in the repository; they made or changed something that is.

| Tool | Author | License | Used for | Address |
| --- | --- | --- | --- | --- |
| Blender 4.2.23 LTS | Blender Foundation | GPL 3.0 or later (does not extend to what is made with it) | baking of occlusion, voxel remeshing | https://www.blender.org |
| Depth Anything V2 Small, ONNX version (`model.onnx`, sha256 afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c) | Lihe Yang and others; ONNX version by onnx-community | Apache 2.0 | heights of the reliefs and statues out of their pictures (`depth.py`) | https://huggingface.co/onnx-community/depth-anything-v2-small |
| Real-ESRGAN x4plus, ONNX version (sha256 249541812cd304f157c230e5019e2710c3ae91204e7f5bb292cd792b4a44cd0d) | Xintao Wang and others; ONNX version by julienkay | BSD 3-Clause | the two skies four times larger (`upscale.py`), then reduced to 4096 x 2048 | https://huggingface.co/julienkay/Real-ESRGAN-onnx, original https://github.com/xinntao/Real-ESRGAN |
| NumPy, SciPy, Pillow, ONNX Runtime | their contributors | BSD 3-Clause, BSD 3-Clause, MIT-CMU, MIT | all scripts | https://pypi.org |

## Pictures and their prompts

### `WallBlocks`

Seamless tileable hand-painted game texture of a wall of large ancient stone blocks, cold blue-grey stone, chunky rounded blocks in staggered courses with chipped beveled edges, dark joints, subtle cracks, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat front view, even lighting, no perspective, no objects, no text

### `Flagstones`

Seamless tileable hand-painted game texture of a floor of large worn flagstones, cold blue-grey stone, irregular rounded rectangular slabs of varied size with chipped beveled edges and dark mortar gaps, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no perspective, no objects, no text

### `TempleFloor`

Seamless tileable hand-painted game texture of a noble temple floor of large square and rectangular polished stone slabs, cold blue-grey and slightly darker slate slabs, worn chipped beveled edges, thin dark joints, a few fine cracks, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no perspective, no objects, no text

### `Stone`

Seamless tileable hand-painted game texture of plain smooth hewn stone surface without any joints or blocks, cold blue-grey stone with subtle chisel marks, faint hairline cracks and mottled color variation, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat view, even lighting, no perspective, no objects, no text

### `Rock`

Seamless tileable hand-painted game texture of rough natural cavern rock face, cold dark blue-grey with subtle violet shadows, chunky angular chiseled planes and ledges, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat front view, even lighting, no perspective, no objects, no text

### `Mountain`

Seamless tileable hand-painted game texture of rugged mountain cliff rock, grey-brown stone with big fractured angular strata and ledges, cool shadows, warm light edges, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat front view, even lighting, no perspective, no plants, no objects, no text

### `Hewn`, the walls of the masons' way

Seamless tileable hand-painted video game texture, flat orthographic front view of a raw solid rock face inside a mine, one continuous massive rock that was split with wedges and picks. Jagged angular faceted planes like broken flint or cleaved basalt, running diagonally and vertically, overlapping shards and stepped cleavage planes of very different sizes from large to tiny, sharp straight broken edges catching light, only a few short dark fractures that start and end inside the rock. It must NOT look like separate stones, cobblestones, paving, cells or a masonry wall: no closed outlines around shapes, no rounded shapes, no mortar lines. Stylized painterly cel-shaded fantasy look like hand painted rock in a 2000s heavy metal fantasy action game, visible angular brush facets. Warm grey-brown stone, muted ochre on the lit edges, slightly violet shade in the recesses. Even overall lighting, same density everywhere, no ledges with flat tops, no moss, no text, no objects.

### `Rubble`

Seamless tileable hand-painted game texture of a pile of stone rubble, broken blue-grey masonry chunks and gravel of different sizes filling the whole picture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no perspective, no text

### `Dirt`

Seamless tileable hand-painted game texture of a trodden dirt mountain path, brown earth with small pebbles, patches of short dry yellow-green grass, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no perspective, no objects, no text

### `Moss`

Seamless tileable hand-painted game texture of dense green moss with small ferns and lichen, deep olive and emerald green, soft clumps, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no perspective, no objects, no text

### `Wood`

Seamless tileable hand-painted game texture of old dark wooden planks, vertical boards with grain, knots, cracks and iron nails, weathered brown, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat view, even lighting, no perspective, no objects, no text

### `Iron`

Seamless tileable hand-painted game texture of hammered black wrought iron plate, dark blue-black metal with dents, worn brighter edges and faint rust stains, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat view, even lighting, no perspective, no objects, no text

### `Gold`

Seamless tileable hand-painted game texture of tarnished ancient gold metal, hammered surface with dents and scratches, warm deep gold with brown and greenish patina in the hollows, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat view, even lighting, no perspective, no objects, no text

### `Bones`

Seamless tileable hand-painted game texture of an ossuary wall, tightly stacked old human skulls and long bones, yellowed ivory bone with dark brown gaps, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat front view, even lighting, no perspective, no text

### `Trim`, the ornament bands

Game texture trim sheet, four horizontal ornament bands stacked, each band repeating seamlessly from left to right across the full width: 1) carved stone frieze of heavy interlocking chain links with tarnished gold inlay, 2) carved stone knotwork molding with thin gold lines, 3) plain worn rounded stone molding with chipped edges, 4) row of carved square stone rosettes with gold studs. Cold blue-grey stone, hand-painted, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat front view, even lighting, no perspective, no text

### `Bronze`, the panels of the great doors

Flat front view of one leaf of a colossal ancient bronze temple door, tall narrow rectangle filling the whole picture edge to edge, six square panels in two columns with relief ornaments of heavy chain links, round studs and a big door ring, framed by thick riveted bronze bands with tarnished gold edges, dark green-brown patina, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even lighting, no perspective, no background, no text

### `Bark`

Seamless tileable hand-painted game texture of old gnarled dead tree bark, deep vertical furrows and ridges, grey brown with cold violet shadows and a few warm highlights, bold readable brush strokes, stylized early-2000s fantasy action game, flat view, even lighting, no perspective, no objects, no text

### `Meadow`

Seamless tileable hand-painted game texture of a dense short wild mountain meadow seen from straight above, thick tufts of short grass blades lying in many directions, clumps with darker gaps between them, muted olive green with some dry straw colored blades, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, flat top-down view, even lighting, no flowers, no ferns, no stones, no perspective, no objects, no text

### `Plants`, put together in `textures.py` from two versions of the first picture and the four plants of the second

Hand-painted game texture of a dense tuft of short wild mountain grass seen exactly from the side, many slender curved blades of different lengths growing up close together from the bottom edge and fanning out at the top, muted olive green with straw colored tips, dark at the roots, bold readable painterly brush strokes, stylized early-2000s fantasy action game, isolated on a transparent background, no seed heads, no flowers, no ground, no soil, no shadow, no text

Hand-painted game texture sheet with four separate plants in a two by two grid with wide empty gaps between them, each seen exactly from the side and growing up from its own bottom: top left a loose tuft of long thin mountain grass that arches over to both sides, straw colored and olive; top right a tuft of dry grass with slender feathery seed plumes; bottom left a small clump of purple heather in bloom; bottom right a small rust and olive colored fern with arching fronds. Painterly, bold readable shapes, stylized early-2000s fantasy action game, isolated on a transparent background, no ground, no soil, no shadow, no text

### `Leaves`

Hand-painted game texture of scattered dead autumn leaves and small twigs lying on the ground seen from straight above, brown, rust and ochre leaves with gaps between them, painterly, stylized early-2000s fantasy action game, isolated on a transparent background, no ground, no shadow, no text

### `Banner`

Tall torn royal war banner of heavy cloth hanging from the top edge, deep royal blue with tarnished gold border and a large gold emblem of a broken chain under a crown, the lower edge ripped to rags with burn holes, painterly hand-painted game texture, stylized early-2000s fantasy action game, flat front view, isolated on a transparent background, no pole, no text

### `Relief1`, hall of carvings

Flat front view of a carved stone bas-relief panel filling the whole picture edge to edge, no frame: a huge muscular quarry slave with a broken iron collar chain on his neck kneels in a stone quarry and lifts a faceted egg-shaped shining stone, long gold inlaid rays spreading from the stone, chained slaves bowed behind him, broken rocks and pickaxes. Cold blue-grey ancient stone, deep rounded high relief, tarnished gold inlay on rays and chains, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even frontal lighting, no text

### `Relief2`, hall of carvings

Flat front view of a carved stone bas-relief panel filling the whole picture edge to edge, no frame: a mighty bearded muscular hero with wild long hair stands with arms spread wide and tears a heavy iron chain apart, links flying, freed people raising their arms on both sides, a horned chained warlord recoiling in the background. Cold blue-grey ancient stone, deep rounded high relief, tarnished gold inlay on the chain, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even frontal lighting, no text

### `Relief3`, hall of carvings

Flat front view of a carved stone bas-relief panel filling the whole picture edge to edge, no frame: five legendary companions standing side by side as heroic statues: a broad bearded smith with a great hammer, a huntress with a longbow and braid, a ferrywoman with a tall oar and hooded cloak, a scholar woman in robes holding an open book, a plain soldier with a round shield and spear. Cold blue-grey ancient stone, deep rounded high relief, tarnished gold inlay on their tools and a gold sun line above them, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even frontal lighting, no text

### `Relief4`, hall of carvings

Flat front view of a carved stone bas-relief panel filling the whole picture edge to edge, no frame: four tall beacon towers with great flames at the corners of a kingdom, joined by a curved shining wall of light made of gold inlaid lines, mountains, forest, lakes and fields between them, a small castle in the middle, monsters and horned demons thrown back outside the wall. Cold blue-grey ancient stone, deep rounded high relief, tarnished gold inlay on flames and the wall of light, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even frontal lighting, no text

### `Relief5`, hall of carvings

Flat front view of a carved stone bas-relief panel filling the whole picture edge to edge, no frame: a very old thin king with a long beard and a simple crown bends down and lays a faceted egg-shaped stone to rest on an altar inside a domed temple, mourning people with bowed heads and candles around him, a sword leaning on the altar, broken chain at its foot. Cold blue-grey ancient stone, deep rounded high relief, tarnished gold inlay on crown, stone and candle flames, hand-painted game texture, painterly brush strokes, soft baked shading, stylized early-2000s fantasy action game, even frontal lighting, no text

### `Facade`, the relief over the great doors

Grayscale clay render, flat orthographic front view, of a monumental symmetrical stone high relief: a colossal heroic bearded man with long wild hair and a stern noble face, bare muscular chest, seen from the hips up, arms raised to both sides, fists tearing a gigantic chain apart above his head, broken links hanging from his wrists to the left and right, a heavy cloth belt, behind him long straight carved sun rays. Matte white clay, soft even frontal light, near parts bright, far background dark grey, smooth rounded sculpted forms, no texture, no color, no text

### statue of the smith

Grayscale clay render, flat orthographic front view, full figure from head to the ground, of a colossal temple statue: a broad massive bearded smith kneeling on one knee, noble calm face looking slightly down, thick braided beard, bald crown with a headband, bare muscular arms, long leather apron with deep carved folds, his left hand rests on a huge upright war hammer beside his raised knee, his right arm is hidden under a heavy draped cloak. He kneels on a square plinth. Matte white clay, soft even frontal light, smooth rounded sculpted forms, isolated on a transparent background, no texture, no color, no text

### statue of the huntress

Grayscale clay render, flat orthographic front view, full figure from head to the ground, of a colossal temple statue: a noble proud huntress kneeling on one knee, calm strong face looking slightly down, thick long braid over her shoulder, fur collar cloak, laced leather bodice armor, bracers, tall boots, one hand holds a huge upright longbow that stands beside her on the ground, the other arm is hidden under the heavy draped cloak. She kneels on a square plinth. Matte white clay, soft even frontal light, smooth rounded sculpted forms, isolated on a transparent background, no texture, no color, no text

### statue of the ferrywoman

Grayscale clay render, flat orthographic front view, full figure from head to the ground, of a colossal temple statue: a solemn ferrywoman kneeling on one knee, deep hood over long straight hair, calm face looking slightly down, long robe with deep flowing folds and a rope belt, one hand holds a huge upright oar that stands beside her on the ground, the other arm is hidden under her heavy draped cloak. She kneels on a square plinth. Matte white clay, soft even frontal light, smooth rounded sculpted forms, isolated on a transparent background, no texture, no color, no text

### statue of the scholar

Grayscale clay render, flat orthographic front view, full figure from head to the ground, of a colossal temple statue: a wise scholar woman kneeling on one knee, calm face looking slightly down, hair in a high bun with a circlet, layered robes with wide embroidered borders and deep carved folds, a huge closed book with metal clasps stands upright on her raised knee held by one hand, the other arm is hidden under her heavy draped mantle. She kneels on a square plinth. Matte white clay, soft even frontal light, smooth rounded sculpted forms, isolated on a transparent background, no texture, no color, no text

### statue of the founder in the relic chamber

Grayscale clay render, flat orthographic front view, full figure from head to the feet, of a colossal symmetrical temple statue: the first king standing upright, heroic and noble, long wild hair and full beard, simple crown, stern calm face looking slightly down, broad muscular bare chest, long heavy cloak falling behind him to the ground, cloth kilt with a wide belt, both hands resting one over the other on the pommel of a giant sword planted point down before him, broken chains hanging from thick iron cuffs on both wrists. He stands on a low square plinth. Matte white clay, soft even frontal light, smooth rounded sculpted forms, isolated on a transparent background, no texture, no color, no text

### `Assets/Sky/storm_night.jpg`

Equirectangular 360 degree panorama sky of a medieval fantasy night, heavy dark violet and blue-black storm clouds lit deep crimson and orange from below by a burning kingdom along the horizon, a huge pale full moon behind torn clouds, faint distant lightning, painterly airbrushed 1980s heavy metal album cover style, only sky with low dark mountain silhouettes at the horizon in the middle of the picture height, no foreground, no text

### `Assets/Sky/first_light.jpg`

Equirectangular 360 degree panorama sky at first light, a great storm breaking up, torn violet-grey clouds with gold and rose light from the horizon, clear pale turquoise gaps, thin far off smoke columns rising from the horizon, painterly airbrushed 1980s heavy metal album cover style, only sky with low blue mountain silhouettes at the horizon in the middle of the picture height, no foreground, no sun disc, no text
