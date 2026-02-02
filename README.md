# ⌨️ Keyboard & Mouse Overlay

A transparent, click-through overlay for Windows that displays real-time keyboard and mouse inputs. Perfect for streaming, tutorials, and gameplay recording.

## ✨ Features

### ⌨️ Keyboard Visualization
- **Custom Layout**: Simplified AZERTY layout (customizable)
  - Row 1: `1`, `2`
  - Row 2: `TAB`, `A`, `Z`, `E`, `R`
  - Row 3: `SHIFT`, `Q`, `S`, `D`, `F`
  - Row 4: `CTRL`, `SPACE`
- **Visual Feedback**: Keys light up when pressed
- **Glow Effect**: Active keys have outer glow
- **Color Coded**: Active vs. inactive states

### 🖱️ Mouse Visualization
- **Click Indicators**: Left/Right/Middle click displays
- **Direction Arrows**: Shows mouse movement direction
- **Smooth Transitions**: Animated fade-out effects
- **Position Independent**: Works anywhere on screen

### 🎨 Customization
- **Adjustable Scale**: 0.5x - 1.0x size
- **Interactive Setup**: Resize and position before locking
- **Saved Settings**: Configuration persists in JSON
- **Color Themes**: Customizable active/inactive colors

### 🪟 Overlay Features
- **Transparent**: See-through black background
- **Click-Through**: Doesn't interfere with clicks
- **Always On Top**: Stays visible over all windows
- **Locked Mode**: Can't be moved accidentally when active

## 📦 Installation

### Requirements
```bash
pip install pygame pynput pywin32
```

### Platform
**Windows Only** - Uses Windows-specific transparency and click-through features

## 🚀 Usage

### Launch
```bash
python KeyboardMouseOverlay.py
```

### Setup Mode
1. **Window appears** with keyboard layout
2. **Resize**: Drag window corners to desired size
3. **Adjust Scale**: Click scale input field
   - Type new value (0.5 - 1.0)
   - Press Enter to apply
4. **Press Enter**: Locks overlay and enables click-through

### Overlay Mode
- **Transparent**: Black areas are see-through
- **Click-through**: Mouse clicks pass through overlay
- **Active**: Displays all keyboard and mouse inputs
- **Exit**: Press `ESC` 3 times quickly (within 1 second each)

## ⚙️ Configuration

### Config File: `overlay_config.json`

```json
{
    "opacity": 0.85,
    "active_color": [100, 150, 255],
    "inactive_color": [40, 40, 50],
    "text_color": [220, 220, 220],
    "position_x": 50,
    "position_y": 50,
    "scale": 1.0,
    "dark_mode": true,
    "keyboard_layout": "AZERTY",
    "window_width": 700,
    "window_height": 300,
    "global_scale": 1.0
}
```

### Customizable Settings
- **opacity**: 0.0 - 1.0 (transparency level)
- **active_color**: [R, G, B] for pressed keys
- **inactive_color**: [R, G, B] for unpressed keys
- **text_color**: [R, G, B] for key labels
- **global_scale**: 0.5 - 1.0 (overall size multiplier)

## 🎯 Use Cases

### Streaming
- Show viewers your keyboard/mouse inputs
- Perfect for gaming streams
- Tutorial demonstrations

### Recording
- Enhance gameplay videos
- Create instructional content
- Document workflows

### Presentations
- Display shortcuts during demos
- Show navigation in real-time
- Educational purposes

## 🔧 Technical Details

### Architecture
- **Engine**: Pygame for rendering
- **Input**: pynput for keyboard/mouse capture
- **Window**: Win32 API for transparency and click-through
- **Threading**: Separate threads for input listeners

### Window Properties
- **Transparency**: WS_EX_LAYERED attribute
- **Click-Through**: WS_EX_TRANSPARENT attribute
- **Always On Top**: HWND_TOPMOST z-order
- **Color Key**: Black (#000000) is transparent

### Performance
- **Frame Rate**: 60 FPS rendering
- **CPU Usage**: ~2-5% (varies with activity)
- **Memory**: ~50-80 MB
- **Latency**: <16ms input display lag

## ⚙️ Advanced Configuration

### Keyboard Layout
Edit `CUSTOM_LAYOUT` in source code:
```python
CUSTOM_LAYOUT = [
    ['1', '2'],
    ['TAB', 'A', 'Z', 'E', 'R'],
    ['SHIFT', 'Q', 'S', 'D', 'F'],
    ['CTRL', 'SPACE']
]
```

### Key Mapping
Edit `KEY_MAP` for special keys:
```python
KEY_MAP = {
    Key.tab: 'TAB',
    Key.shift: 'SHIFT',
    Key.ctrl_l: 'CTRL',
    Key.space: 'SPACE'
}
```

### Mouse Direction Detection
Adjust `DIAGONAL_THRESHOLD` (0.0 - 1.0):
- Lower = more diagonal arrows
- Higher = more cardinal (up/down/left/right) arrows

## ⚠️ Troubleshooting

### Overlay not transparent
- Ensure Windows Aero is enabled
- Update graphics drivers
- Try different display mode

### Can't click through overlay
- Verify overlay is in "Overlay Mode" (press Enter)
- Check if setup mode is still active
- Restart application

### Keys not showing
- Check pynput has input permissions
- Ensure overlay window is visible
- Verify key is in custom layout

### Can't exit (ESC not working)
- Press ESC 3 times rapidly (< 1 second apart)
- Close from Task Manager if needed
- Check console for errors

### Window position wrong
- Delete `overlay_config.json`
- Restart and reposition
- Manually edit config file

### Scale not applying
- Click inside scale input field
- Type value between 0.5 and 1.0
- Press Enter to confirm
- Press Enter again to lock overlay

## 📝 Tips & Best Practices

1. **Positioning**: Place in corner for streaming overlays
2. **Scale**: Start at 1.0, reduce if too large
3. **Colors**: High contrast for visibility
4. **Testing**: Test in setup mode before locking
5. **Backup Config**: Save `overlay_config.json` for presets

## 🎨 Color Schemes

### Default (Blue Theme)
```json
"active_color": [100, 150, 255],
"inactive_color": [40, 40, 50]
```

### Green Theme
```json
"active_color": [50, 255, 100],
"inactive_color": [30, 50, 40]
```

### Red Theme
```json
"active_color": [255, 80, 80],
"inactive_color": [50, 30, 30]
```

### Purple Theme
```json
"active_color": [200, 100, 255],
"inactive_color": [50, 35, 60]
```

## 🔐 Privacy & Security

- **Local Only**: No network activity
- **No Recording**: Doesn't save inputs
- **No Keylogging**: Only displays, doesn't store
- **Open Source**: Full code visibility

## 📋 Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Enter (Setup) | Lock overlay and enable click-through |
| ESC × 3 (Overlay) | Exit application |
| Click + Drag (Setup) | Move window |
| Corner Drag (Setup) | Resize window |

## 🎬 Perfect For

- ✅ Gaming streams (show APM, combos)
- ✅ Software tutorials (display shortcuts)
- ✅ Speed typing videos
- ✅ Gaming montages
- ✅ Educational content
- ✅ Workflow demonstrations

---

**Version**: 1.0  
**Python**: 3.7+  
**Dependencies**: pygame, pynput, pywin32  
**Platform**: Windows only  
**Made by**: Loïs Beeckmans & IA