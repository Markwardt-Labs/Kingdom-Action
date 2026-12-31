# Interface

Menus, the display and the speech bubbles. All of it is built in code from `Workbench`, which makes the parts, and `UiKit`, which holds letters, colors and iron frames. The canvas is 1600 by 900 and scales with the window.

## Keyboard, mouse and gamepad

Every screen can be used with any of the three. One control always has the focus, the keys the hero walks with move it, and a panel gives it back to where it came from. `IInputBindings` names the key or button an action is on for whatever was used last, and tells when that changes, so that all hints follow.

## Screens

`Screens` goes from one to the next behind a black sheet (`Veil`). It orders what the next one needs and shows a loading screen only if that is not there yet. The hall of heroes orders whoever is next in the list ahead of time.

## The fire behind the menus

Main menu, maker of the hero and first scene all happen in one world: that of a new campaign, waiting to begin. `Vigil` films its hero there. The main menu shows him from behind, looking over the campfire at the burning capital, and the maker goes around him to his face. `Screens` only fades one set of controls into the other, and when the player begins, the camera goes back behind him and the story takes over from that picture without a veil.

If the campaign played last is past the change, its champion stands in the soldier's place with the colors of that campaign. He belongs to the vigil and not to the world, so a new campaign still finds its soldier on the log. The maker fades between the same two bodies when it shows what he will become.

## Bubbles

A bubble belongs to a head in the world. `BubbleSeat` tries the places around it and takes the best: whole in the picture, off every face that is seen, off the body of the speaker and during play off the whole hero, and close to where it was, so that it does not jump from side to side. Lines are broken from the whole text before the first letter is shown, so that nothing moves while it is written. If the speaker is out of the picture, the bubble sits at the edge on their side.

## The display

Health appears when it changes and fades when nothing happens. Hints stay until what they explain has been done.

## The stand

`HallStage` is the pedestal in the gatehall that the hall of heroes uses. It turns the body and not the camera, so the light stays where it flatters. Going nearer moves the picture from the middle of the body to the head, wherever the head is. Everybody fills the picture, except that both bodies of the hero are seen from equally far away, so that one sees how much he has grown.
