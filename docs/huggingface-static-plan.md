# Hugging Face Static Space conversion plan

## Hosting fit

Hugging Face currently makes Static Spaces available without a subscription. Spaces that execute Docker, Gradio or other Python services on CPU Basic require a Pro, Team or Enterprise subscription. Static hosting cannot run the current FastAPI and Streamlit processes.

The proposed Space serves a static page and performs inference locally in JavaScript. It needs no API server, database, model download at runtime, paid hardware, or browser-to-server prediction request. A cold Space can have hosting startup behavior, but an already loaded page can calculate predictions without waiting for an API round trip.

## Size and browser work

Measured from the saved M2 artifact:

- Pipeline input after one-hot encoding: 36 values, comprising 8 numeric features and 28 neighborhood indicators.
- MLP: 36 × 64 first-layer weights, 64 hidden biases, 64 output weights and one output bias. Total: 2,433 learned weights and biases.
- Original trusted joblib artifact: 95,047 bytes. This includes Python object and estimator metadata and should not be shipped to the browser.
- The learned values alone require approximately 9.5 KiB as float32 or 19 KiB as float64, plus small preprocessing metadata. JSON decimal encoding increases transfer size. Record actual minified and gzip sizes after export.
- Each prediction requires about 2,300 multiply-add operations and 64 ReLU activations. This is a very small CPU workload for current desktop and mobile browsers. The actual page transfer and memory use must be measured after building it.

## Implementation sequence

1. Add a deterministic exporter for the approved MLP pipeline. Extract the eight numeric imputation and scaling values, the fitted neighborhood categories and imputation behavior, dense layer weights and biases, ReLU activation, and target inverse scale. Emit a versioned JSON model manifest with source model digest, schema version, algorithm, dimensions, and output-unit metadata. Fail if the artifact digest or expected pipeline structure does not match.
2. Write a small dependency-free JavaScript inference function. Validate the same nine fields and supported ranges as the FastAPI schema. Build features in the encoder's exact order, use the fitted imputation values, ignore unknown categories consistently with the current encoder, and reverse target scaling to historical USD.
3. Replace the Streamlit interface for this Space with accessible static HTML, CSS and JavaScript. Keep the educational scope disclaimer and clearly show model version. Add a useful error for invalid input and show an estimate only after all fields validate.
4. Add Python-versus-JavaScript parity tests over representative examples, including every known neighborhood, missing training values if public validation permits them, numeric boundary cases and unknown categories. Compare with a strict absolute tolerance such as one cent and investigate any larger difference.
5. Test malformed and tampered model JSON, unsupported schema versions, nonfinite outputs, absent fields, and invalid user values. Verify model digest in CI before conversion and publish the converted JSON digest with the release manifest.
6. Add a Static Space README with `sdk: static`, build a local static preview, run browser tests, and measure model JSON bytes, gzip bytes, page transfer size, memory, and prediction time on desktop and mobile-class hardware.
7. Keep Hugging Face publication as a manual, approved release. Confirm that publishing the source data and derived model is permitted. Static Spaces expose their source and model assets publicly. Do not upload the Space or model until source terms and model promotion are approved.

## Expected architecture

```text
Browser
  ├── static form and validation
  ├── versioned exported preprocessing/model JSON
  └── JavaScript preprocessing and MLP inference

Hugging Face Static Space
  └── serves public static assets
```

## Release checks

- A known fixture produces the same USD prediction in Python and JavaScript within the agreed tolerance.
- All public inputs pass equivalent bounds, category and finite-number checks.
- The selected model artifact matches the trusted M2 or later approved digest before conversion.
- The exported JSON records the source artifact digest and model/schema versions.
- Production upload waits for explicit model approval and verified data/model publication terms.
- No paid Hugging Face hardware is selected.

## Decisions already fixed

- Use the existing 64-unit MLP candidate if its source terms and promotion review pass. Its fitted hidden layer has 64 ReLU units.
- Preserve the current nine-field request contract and historical USD output.
- Run inference in the user's browser. This removes the paid compute requirement and avoids transmitting property inputs to a prediction server.
- Keep the FastAPI and Streamlit paths available for local coursework and container deployments while adding the static Space as a separate delivery target.
