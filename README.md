# Nachtabteil: a travel site for night trains

A concept site by [Daniel Pohorilyi](https://danielpohorilyi.com). The company, its prices and its availability are fictional.

![Nachtabteil: the train window on the start page, the cabin picker, the phone version](docs/screens.jpg)

**Open the site:** [nachtabteil.vercel.app](https://nachtabteil.vercel.app) (in German)

## What it does

- **The start page is a train ride.** Scrolling moves the clock from 20:41 in Stuttgart to 08:22 in Venice. City, fields, a station and the Alps pass the window.
- **Five trips** to Venice, Vienna, Innsbruck, Lake Como and Stockholm, each with a programme by day.
- **Night and cabin.** Pick a date and see which berths are still free on a plan of the carriage. The total updates with every choice.
- **Rules a real operator needs:** children only with an adult, women-only cabins, a waiting list for full nights, deposit and cancellation costs in euros.
- **Owner's view:** the request as it would arrive on the phone, with an answer to send back.
- **German and Russian.**

## How it's built

Plain HTML, CSS and JavaScript with one WebGL2 shader. No framework, no build step.

- **The view is layered.** The compartment, the landscape loops and the oncoming train are Blender renders. The shader puts them together and handles speed and light.
- **Heavy parts load later.** The first picture and text are there before the scene.
- **No WebGL?** The ride becomes a series of still images with the same text.

## Run it

There is nothing to install or build. Open `index.html` in a browser, or serve the folder:

```bash
npx serve .
node test.js    # checks the calculations
```

Useful addresses: `?demo=1` opens the owner's view with a sample request, `?heute=2027-05-01` pretends it is another day.

## Files

| File | What is in it |
|---|---|
| `daten.js` | texts, prices, options |
| `rechnen.js` | calculations and availability, also runs in Node |
| `seiten.js` | pages and forms |
| `szene.js` | the main scene |
| `stil.css` | styles |
| `gemeinsam/` | small shared kit: router, dates, formatting, dialogs, fonts |
| `blender/` | Python scripts that build and render the scenes |
| `test.js` | tests for `rechnen.js` |

File names and comments are mostly German, like the site.

## Good to know

- Nothing is sent or stored on a server. The last step shows what the business would receive.
- Free dates are generated from a seed, so they stay the same between visits.
- Works with a keyboard, on phones from 320 px, and with reduced motion switched on.
- The fonts come from Google Fonts under the [SIL Open Font License](https://openfontlicense.org).
