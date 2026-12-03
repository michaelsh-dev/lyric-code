# 🎵 Lyric Code

A Python-based lyric video generator for creating animated lyric videos with customizable text effects, timing, and video rendering.

## 🎬 Demo

**Example lyric video:**

[▶️ Watch the Demo Video](./hasil.mp4)

> The demo above is generated using this project.

## ✨ Features

- 🎵 Generate lyric videos from custom lyrics
- 🎨 Customizable lyric text and visual styling
- ✨ Animated lyric effects
- ⏱️ Adjustable lyric timing
- 🎥 Automated video rendering
- 🔤 Custom font support
- ⚡ Python-based rendering pipeline

## 🛠️ Technologies

- **Python**
- **NumPy**
- **OpenCV**
- **Pillow**
- **FFmpeg**

## 📁 Project Structure

```text
lyric-code/
├── CARA_PAKAI.txt
├── lyrics.py
├── render.py
├── hasil.mp4
├── README.md
└── .gitignore
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/michaelsh-dev/lyric-code.git
cd lyric-code
```

### 2. Install the required Python packages

Install the required dependencies with:

```bash
pip install numpy opencv-python pillow
```

Make sure **FFmpeg** is also installed and accessible from your system PATH.

### 3. Prepare the lyrics

Configure your lyrics and timing according to the instructions provided in:

```text
CARA_PAKAI.txt
```

### 4. Generate the lyric video

Run the Python scripts according to the workflow described in `CARA_PAKAI.txt`.

Example:

```bash
python lyrics.py
python render.py
```

The rendered video will be generated as an MP4 file.

## ⚙️ Configuration

The rendering system supports customization such as:

- Video resolution
- FPS
- Lyric timing
- Text animation
- Font
- Text styling
- Rendering parameters

Configuration details are explained in `CARA_PAKAI.txt`.

## 📌 Notes

This project uses FFmpeg for video processing and rendering.

Make sure the required font files and FFmpeg installation are correctly configured before running the renderer.

## 👨‍💻 Author

**Michael Stefanus Hardyan**

GitHub:  
https://github.com/michaelsh-dev