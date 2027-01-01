# Browser frontend

[index.html](index.html) contains the layout and dialogs. [app.js](app.js) manages navigation, local API calls, editor rendering and interaction. [app.css](app.css) defines responsive layouts. [iris.svg](iris.svg) is the icon.

Run `python iris.py` from the repository root. Opening index.html directly misses the API and same-origin checks. There is no frontend bundler. Run `node --check frontend/app.js` when Node is available, then test the [screen flows](../docs/UX.md) in a browser.
