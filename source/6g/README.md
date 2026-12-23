# Production notes

The published player in `docs/6g` works without a build. The steps below reproduce the Linux production workflow. Run them from this directory. They overwrite generated files in the local checkout.

## Film

Use Python 3.11 in a virtual environment and an FFmpeg build with libx264 and AAC. The release was muxed with FFmpeg 7.0.2. The individual Kokoro narration WAVs are included. No model or hosted API is needed to render them.

```bash
python3 -m pip install -r requirements.txt
bash render.sh
```

Set `FF` to an alternate FFmpeg executable if needed. The renderer reuses shots in `clips/`. Remove individual cached shots after editing them. Scene 32 was superseded by 34 and 35. Scene 33 is the silent end card. The order and chapter timings are in `assemble.py`. After changing timing, update the camera cues and frame count in `live/src/main.rs` and rebuild the live player. To regenerate only the viewing guide, run `python3 guide.py`.

To synthesize replacement speech, install kokoro-onnx and soundfile, put the [Kokoro model and voice bank](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1) in a local directory, move the affected WAVs out of audio, then run `KOKORO_DIR=/path/to/models python3 read.py am_michael`.

## Live edition

The MP4 is the clock. Rust and FFrames generate 6,794 samples of camera, beam, bandwidth and cargo motion. Three.js renders the harbour in the browser. The two post ranges are calibrated to 30 and 31 metres. The moving dots illustrate paths in slow motion. The cone illustrates direction. The film separately shows the calculated array field.

The committed GLB and track.json let you rebuild the browser app without Blender or Rust. Use Node.js with npm and the Python environment above.

```bash
python3 fonts.py
cd live
npm ci
bash publish.sh
```

Optional steps before publishing, from the live directory:

- To regenerate the Blender assets, run `python3 model.py` in a separate Python environment with bpy 4.5.3. It resets the scene in that process. Alternatively edit the published Harbour.blend and export Harbour.glb. Place both in live before running publish.sh.
- To regenerate track.json, use stable Rust with Cargo, native build tools, pkg-config, NASM and libclang. Run `cargo run --locked > track.new && mv track.new track.json`.
- For Chromium playback checks install Playwright and its Chromium browser, set `D` to the absolute path of docs/6g, and run check.py in each of the two source directories.
