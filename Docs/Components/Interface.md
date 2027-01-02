# Interface

Menus, the display and the speech bubbles. All of it is built in code from `Workbench`, which makes the parts, and `UiKit`, which holds letters, colors and iron frames. The canvas is 1600 by 900 and scales with the window.

## Keyboard, mouse and gamepad

Every screen can be used with any of the three. One control always has the focus, the keys the hero walks with move it, and a panel gives it back to where it came from. `IInputBindings` names the key or button an action is on for whatever was used last, and tells when that changes, so that all hints follow. What lies only on a stick is called after it. A key is called what is printed on it, which depends on the layout.

Only the control with the focus looks chosen, also after a click. The mouse gives the focus to what it touches, but what it merely still rests on after the keys have moved on looks like the rest.

The engine finds the next control by where it lies, which is wrong where something else is nearer than what is meant: there the neighbors are set by hand (`Lead` in the hall and the maker of the hero). It also repeats held keys but not a held gamepad, which `CursorRepeat` does instead, and takes one push of a stick for many, which `StickPush` sorts out.

## Screens

`Screens` goes from one to the next behind a black sheet (`Veil`). It orders what the next one needs and shows a loading screen only if that is not there yet. The hall of heroes orders whoever is next in the list ahead of time, and whoever the story does not need is let go of on the way out, or they would fill the memory of the graphics card. `SceneLoader` loads on a second thread, except without a display, where the engine cannot do that safely.

The first world after the start goes through a `Rehearsal` before the sheet is drawn away: whatever appears only in the middle of a fight or a scene is drawn once behind the loading screen, which stays to be seen for that long. The graphics card prepares a thing when it is first drawn, and the game would stand still for a moment each time. The first start on a machine takes a few seconds longer for it, every later one hardly.

## The fire behind the menus

Main menu, maker of the hero and first scene all happen in one world: that of a new campaign, waiting to begin. `Vigil` films its hero there. The main menu and the maker show the same `Portrait` of him, from the front with the burning capital behind him, taken by a camera that never moves, so choosing a new campaign changes only the controls, which `Screens` fades in and out, and the story can start from exactly that picture. When the player begins, the vigil lets go of the camera and fades its lamps out, and the story takes over from that picture without a veil.

If the campaign played last is past the change, its champion stands in the soldier's place with the colors of that campaign. He belongs to the vigil and not to the world, so a new campaign still finds its soldier on the log.

## Bubbles

A bubble belongs to a head in the world. `BubbleSeat` tries the places around it and takes the best: whole in the picture, off every face that is seen, off the body of the speaker, off the name of a place while it is shown, and during play off the whole hero, and where it was, so that it does not jump from side to side. If it has to change sides, it never slides across the face. Lines are broken from the whole text before the first letter is shown, so that nothing moves while it is written. If the speaker is out of the picture, the bubble sits at the edge on their side.

## The display

Health appears when it changes and fades when nothing happens. Hints stay until what they explain has been done. What can be done with something is written at the thing, but above the head of the hero where he would stand behind the words.

A key or trigger that is held through a scene has to be let go of before it counts again.

## Campaigns

Each time a campaign is written down it gets the next number (`Campaign.Turn`). The highest one is what "Continue" goes on with. The date is only shown, and decides among campaigns without a number, since the clock of a computer can be wrong.

The text size in the settings is for what is read while playing: bubbles, told text, hints and the note about saving. Told text grows less than the rest, since two lines of it have to fit the lower bar. Menus are large already and stay as they are.

## The stand

`HallStage` is the pedestal in the gatehall that the hall of heroes uses. It turns the body and not the camera, so the light stays where it flatters. Going nearer moves the picture from the middle of the body to the head, wherever the head is. Everybody fills the picture, except that both bodies of the hero are seen from equally far away, so that one sees how much he has grown.
