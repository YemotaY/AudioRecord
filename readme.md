# Audio Recorder for Linux

A small, lightweight audio recorder for Linux that captures the audio being sent to the **current default audio output**.

The application uses **PipeWire/PulseAudio** to capture the default sink's monitor source and **FFmpeg** to encode the recording as an uncompressed WAV file.

## Features

* Simple graphical user interface
* Record and Stop buttons
* 3-second countdown before recording starts
* Automatically detects the current default audio output
* Records system/application audio rather than microphone input
* Uses the default sink's monitor source
* Saves recordings as WAV files
* No manual audio-device configuration required
* Designed for Arch Linux and PipeWire-based systems

## How it works

When you press **Record**, the application:

1. Determines the current default PipeWire/PulseAudio sink.
2. Finds its monitor source.
3. Starts a 3-second countdown.
4. Starts FFmpeg and records the monitor source.
5. Continues recording until **Stop** is pressed.
6. Opens a file-save dialog.
7. Moves the resulting WAV file to the selected location.

Conceptually, the audio path looks like this:

```text
Applications
     │
     ▼
  PipeWire
     │
     ▼
Default Audio Sink
     │
     ├──────────► Speakers / Headphones
     │
     └──────────► Monitor Source
                       │
                       ▼
                     FFmpeg
                       │
                       ▼
                    WAV File
```

This means the recorder captures the audio that is being sent to the default output, rather than recording from a physical microphone.

## Requirements

* Linux
* PipeWire
* `pipewire-pulse`
* FFmpeg
* Python 3
* Tkinter
* `pactl`

The project is primarily intended for **Arch Linux**.

## Installation

### Arch Linux

Install the required packages:

```bash
sudo pacman -S pipewire pipewire-pulse ffmpeg python tk
```

Make sure PipeWire and its PulseAudio compatibility layer are running.

You can test the audio interface with:

```bash
pactl info
```

You should see information indicating that the PulseAudio interface is running on PipeWire.

You can also check the current default sink:

```bash
pactl get-default-sink
```

For example:

```text
alsa_output.pci-0000_00_1f.3.analog-stereo
```

Its monitor source will normally be:

```text
alsa_output.pci-0000_00_1f.3.analog-stereo.monitor
```

## Usage

Clone or download the project and run:

```bash
python audio_recorder.py
```

The application window will appear.

### Recording

Click:

```text
● Record
```

The application will display:

```text
Starting in 3...
Starting in 2...
Starting in 1...
```

After the countdown, recording begins.

The status changes to:

```text
Recording
```

Play whatever audio you want to capture.

### Stopping

Click:

```text
■ Stop
```

The recording is finalized and a save dialog appears.

Choose a filename and location, for example:

```text
~/Music/my-recording.wav
```

The resulting file is a standard PCM WAV file.

## Output format

Recordings are currently created with:

* Container: WAV
* Codec: PCM signed 16-bit
* Sample rate: 48 kHz
* Channels: Stereo

Because WAV uses uncompressed PCM audio, files can be relatively large.

As a rough example, stereo 48 kHz / 16-bit audio requires approximately:

```text
192 KB/s
11.5 MB/min
691 MB/hour
```

## Why the default sink monitor?

PipeWire can have multiple audio outputs, such as:

* Built-in speakers
* Headphones
* HDMI
* DisplayPort
* USB DAC
* Bluetooth headphones

Rather than recording every output simultaneously, this project records the **monitor of the current default sink**.

This avoids accidentally duplicating audio when multiple outputs are available.

For example:

```text
Default sink:
    Built-in Audio Analog Stereo

Monitor:
    Built-in Audio Analog Stereo.monitor
```

If you change your default audio output before starting a new recording, the application automatically detects the new sink.

## Changing the default output

You can inspect available sinks with:

```bash
pactl list short sinks
```

You can inspect the current default sink with:

```bash
pactl get-default-sink
```

The application reads the default sink when **Record** is pressed, so there is no need to restart the application after changing your audio output.

## Troubleshooting

### `pactl: command not found`

Install the PipeWire PulseAudio compatibility package:

```bash
sudo pacman -S pipewire-pulse
```

Then try:

```bash
pactl info
```

### No default sink

Check:

```bash
pactl get-default-sink
```

If this fails, make sure your PipeWire audio session is running.

Check:

```bash
systemctl --user status pipewire
```

and:

```bash
systemctl --user status pipewire-pulse
```

### No monitor source

List available sources:

```bash
pactl list short sources
```

You should normally see a source ending in:

```text
.monitor
```

For example:

```text
alsa_output.pci-0000_00_1f.3.analog-stereo.monitor
```

### FFmpeg cannot open the monitor

First check that FFmpeg is installed:

```bash
ffmpeg -version
```

Then try recording the monitor manually:

```bash
ffmpeg -f pulse -i "$(pactl get-default-sink).monitor" test.wav
```

Press `Ctrl+C` after a few seconds and check whether `test.wav` contains the expected audio.

### Tkinter is missing

Install Tk:

```bash
sudo pacman -S tk
```

Then test:

```bash
python -m tkinter
```

A small test window should appear.

## Project structure

A minimal installation can consist of:

```text
audio-recorder/
├── audio_recorder.py
├── README.md
└── LICENSE
```

## Permissions and privacy

This application records audio from the system's default output monitor.

It does not require root privileges.

It does not intentionally upload, transmit, or store recordings anywhere other than the temporary recording file and the location selected by the user.

Be aware that recording system audio may capture copyrighted material, private communications, or other content. Make sure you have the appropriate permission to record and use the audio.

## License

This project is licensed under the **MIT License**.

Copyright (c) 2026 YemotaY

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Acknowledgements

This project relies on:

* **PipeWire** for the Linux audio infrastructure.
* **PulseAudio compatibility** through `pipewire-pulse`.
* **FFmpeg** for audio capture and WAV generation.
* **Python** and **Tkinter** for the application interface.

---

Made for simple, local system-audio recording on Linux.
