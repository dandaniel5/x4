this all ai generated mess i konda watch it, may be later i will make it less messy.

# X4 Compressor (Slogrithm)

X4 is a high-performance file compression tool implementing the "Slogrithm" concept — a universal dictionary-based compression that maps file sequences into a shared global dictionary.

The project features both a **Web-based GUI** and a powerful **CLI Engine**.

## 🚀 Key Features

- **Universal Dictionary**: Uses a dynamic, growing dictionary stored in IndexedDB (Web) or JSON (CLI) that learns from every file you compress.
- **Extreme Compression**: Capable of achieving 90%+ reduction on repetitive data by mapping large chunks (up to 64-bytes) to short indices.
- **Hybrid Implementation**:
  - **Browser GUI**: High-speed linear indexing using Uint32 arrays, integrated with local storage.
  - **CLI Tool (`x4c`)**: Advanced mathematical engine using **BigInt Polynomial Evaluation** with a Divide-and-Conquer optimization ($O(N \log N)$) to uniquely represent files as massive base-N numbers.
- **Bit-Perfect Integrity**: Verified with SHA-256 checksums to ensure zero data loss.

## 🛠️ Components

### 1. Web Compressor

A modern, dark-themed web interface built with Vanilla JS/CSS.

- **Features**: Drag-and-drop, real-time logs, compression stats, and a built-in database manager for saved compressed files.
- **Tech**: HTML5, CSS3 (Glassmorphism), IndexedDB, Vite.

### 2. CLI Engine (`x4c` & `x4_core.py`)

A Python-powered backend for heavy-duty compression.

- **`x4c`**: A Zsh wrapper for the core logic.
- **`x4_core.py`**: The mathematical heart. Uses a recursive tree structure to handle billion-digit BigInt calculations required for the "Single Number" compression model without the traditional $O(N^2)$ performance penalty.

## 📖 Usage

### Web

Open the `index.html` (or run `npm run dev`) to access the GUI.

### CLI

```bash
# Compress a file
./x4c compress path/to/file

# Decompress a file
./x4c decompress path/to/file.x4
```

## 📜 License

MIT
