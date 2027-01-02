# World

The Founder's Vault as it is played: `World`, `VaultShell`, `Dressing` with the fixtures in `Source/World/Vault/`, the air, the fires and the camera.

## Rooms and their two states

`VaultShell` puts all areas in place at their absolute coordinates and shows only those that can be seen from the one the hero is in. The doors of the way in stand in one line, so there that is also the room after the next. Each comes with nodes for both states of the temple, whole (`Before`) and falling (`After`), and the one that is not played is hidden and its collision taken away. A scene may bring a single room into the other state while the rest stays as it is. `Dressing` then builds everything that moves from the marks in the models. Fires that burn in both states and the capital stay as they are, since making them anew would be seen as a halt in the middle of the transformation.

## Fixtures

Whatever moves by itself is an `IFixture` and is stepped by the world. What can hurt is also an `IPeril`, which can say whether it threatens a place: safe ledges, comrades and the bot that tests the game all ask that. Traps show themselves before they strike: blades swing in a steady beat, the mouths of the darts glow and hiss, slabs tremble and shed grit. A slab that rises again bears weight as soon as it looks as if it did.

What is destroyed before the eyes of the player goes the same way everywhere: the thing is swapped for a model of its pieces, which `Shards` throws about, or `Rockfall` drops boulders and puts a closed pile in their place while the dust hides it. `CaveIn` brings a ceiling down behind the hero on his last run. It keeps to his pace and only looks as if it might catch him, and there is no way back through it.

## Ways

`WayMap` knows where feet can go. The meshes are baked ahead for the four shapes the temple takes while the story goes on (whole, bridge gone, undercroft caved in, falling), because baking takes seconds. Stairs are slopes to the feet and nobody can step up, so the bake hardly climbs either, and ways lead around low things such as the logs at the camp. It follows the shell, and changes with it. What moves or falls is not in them: gates are held by the story, and blades are watched for by those who walk.

## Light and air

`AirBook` holds one `Air` for every area and state: ambient light, exposure, fog, dust, the color of the edge light on characters, the sound of the place and how much it echoes. `Atmosphere` goes from one to the next while the hero walks. The upper tunnels of the masons have a cool air of their own, so that daylight is felt before the way out is seen. Indoor airs still carry the sky, because it is seen through doors and broken vaults.

Fires are the light of nearly every room. Only the few nearest cast shadows, more of them with a higher setting, and the change fades so that it is not seen. A shadow of a lamp that shines in all directions draws the room again for each of its sides, and would cost more than everything else together.

What the shaders move goes by `world_time` and never by `TIME`, which runs on in a pause and knows no slow motion. `Atmosphere` counts it at the pace of the world and starts it again after almost four hours, at a length at which nearly all that sways and drifts is back where it began. The hall of heroes sets it through an air of its own.

## The meadow

`Meadow` is the grass outside the temple. Thousands of cards baked into the model would weigh more than the rest of the area, so the builder (`Scripts/Support/Vault/sowing.py`) only writes a point for each plant, and the game draws them as multimeshes in tiles.

It is sown in layers: a dense lawn, and over it drifts of arching grass, plumes, heather and ferns, thickest along walls, rocks and trees. One try in each cell of a grid leaves no bare patches. Nothing grows where a ray from above meets stone, and the lawn gets short before it ends at the trodden track, the fire and the slabs. In the forecourt only tufts stand in the joints, and none where one comes up the steps.

Ground and grass take their color from the same function (`LevelGrowth.gdshaderinc`), so the one goes over into the other, and each plant has the baked shade of the ground under it. The wind is the one that moves the leaves. Blades bend away from the feet of whoever stands in them (`VaultShell.Tread`). Lower effects draw fewer plants; since those of a tile come in no order, any share of them covers it evenly.

The smoothed edges of the blades make the engine draw the meadow among the see-through things, sorted by distance, as water is too. Both have a lower render priority than every effect, or a patch behind a flame or a puff of smoke could be painted over it.

## The capital

`Capital` is Highcrown under siege with the whole valley around it, a stand-in with little detail until the real city is built. It is part of the world outside the temple: seen over the fire of the camp, from the path, and from the opening above the doors. One unit of its model is four meters, and it is turned so that its gate faces the camp. The opening flies out to it and back, so the picture never has to change to another place. By day only the value `morning` of its materials differs. The sky is that of the world, and the shaders let the land go over into the color of its horizon.

Everything that stands there more than once is one `MultiMesh` for each kind, filled from sets of points in the model. All motion, from smoke to the marching army, is made by the shaders (`Shaders/Capital*`) and needs no work for each thing. They take the light of the fires from a map of the ground in place of real lamps. Soldiers are drawn larger than they would be, or nobody would see them.

## The camera

`ChaseCamera` pulls a ball from the hero's heart to where it wants to be and stops it before walls. If that brings it too close, it tries both shoulders, and with a wall right behind the hero it rises and looks over his head. Whoever comes between it and the hero fades until he can be seen through, unless he is locked on to them, and much less so if they are striking at him. In a fight it leans toward the enemy, on stairs it looks along them, and it comes around by itself when the player does not steer it. Scenes take it over with `Film` and give it back in a blend, or in a cut if their last picture shows him from the front. Between two pictures it turns and tilts but never rolls, and a picture can lead it in a circle around somebody (`Shot.Around`). Pictures are composed for 16 to 9. A narrower window keeps their width and sees more above and below. A wider one keeps it too, as the bars above and below give way until nothing is left of them, and what is told stands on the picture then.

What no wall stops can still come between him and the lens. Actors thin out by themselves (`Figure.Thinned`), and swinging blades, twisted trees, torches, braziers, banners and grass dissolve in a dither where they are nearer than their material's `near_fade` (`LevelThin.gdshaderinc`, which `LevelNear.gdshader` puts into the painted level shader). Flames just get fainter.
