# Reference claim checker

A dependency-free Python checker with a small browser interface. It compares each answer sentence with the closest reference sentence using meaningful-word overlap and labels it supported, uncertain, or unsupported. This is a lexical baseline, not semantic entailment.

## Deploy on Netlify

The static site is in `netlify_site/`. The checker now runs entirely in the browser, so it does not need `app.py` or a Python server when hosted.

1. Open [Netlify Drop](https://app.netlify.com/drop).
2. Drag the `netlify_site` folder onto the drop area.
3. Open the `*.netlify.app` URL Netlify provides.

The page includes downloadable `reference.txt` and `answer.txt` sample files. Download both, upload them in the page, and press **Check answer**. The browser runs the checker locally; uploaded text is not sent to Netlify. For future updates, drag the updated `netlify_site` folder into the site's deploy area.

## Run the Python web app locally

From this folder in PowerShell:

```powershell
python app.py
```

Then open `http://127.0.0.1:8000` in a browser. Upload a reference `.txt` file and an answer `.txt` file, then select **Check answer**. Stop the local server with Ctrl+C. Files are checked by the local Python process; the app does not send them to an external service.

## CLI

```powershell
python checker.py reference.txt answer.txt
```

The CLI prints JSON. The function API is `check(reference_text, answer_text)` in `checker.py`.

## Three examples

Reference: “Customers may return unopened items within 30 days. Refunds are issued to the original payment method.”

- Supported: “Customers may return unopened items within 30 days.”
- Unsupported: “Customers receive a free gift with every purchase.”
- In between: “Refunds arrive within 2 days.” It shares the refund topic, but the policy says nothing about timing.

Run `python -m unittest -v` to exercise these examples.

## Limitations

Paraphrases can be missed; a sentence can repeat reference words while changing the meaning; sentence splitting can mishandle abbreviations; and the checker does not detect missing required facts. Treat verdicts as a review aid.
