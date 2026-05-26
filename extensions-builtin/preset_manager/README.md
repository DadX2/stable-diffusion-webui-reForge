# Preset Manager Extension

This extension allows you to save and load presets for DynamicThresholding (CFG-Fix) Integrated and LatentModifier Integrated extensions.

## Features

- **Save Presets**: Save your current DynamicThresholding and/or LatentModifier settings as named presets
- **Load Presets**: Load saved presets to quickly apply your favorite configurations
- **Delete Presets**: Remove unwanted presets
- **Persistent Storage**: Presets are saved to disk and persist after program restart
- **Type Selection**: Choose to save settings for DynamicThresholding, LatentModifier, or Both

## Installation

This extension is built-in and should be automatically available. If not, ensure it's enabled in the Extensions tab.

## Usage

### Saving a Preset

1. Configure your DynamicThresholding and/or LatentModifier settings as desired
2. Open the "Preset Manager" accordion (usually at the top of the script list due to high priority)
3. Enter a name for your preset (e.g., "High CFG Fix", "Detailed Portrait")
4. Select the preset type:
   - **DynamicThresholding**: Save only DynamicThresholding settings
   - **LatentModifier**: Save only LatentModifier settings
   - **Both**: Save settings from both extensions
5. Click "💾 Save Current Settings as Preset"

### Loading a Preset

1. Open the "Preset Manager" accordion
2. Select a preset from the "Load Preset" dropdown
3. Click "📂 Load Selected Preset"
4. The settings will be applied immediately to the UI
5. Generate your image with the loaded settings

### Deleting a Preset

1. Select the preset you want to delete from the dropdown
2. Click "🗑️ Delete Selected Preset"

## Preset Storage

Presets are stored in JSON format at:
```
extensions-builtin/preset_manager/presets/presets.json
```

You can manually edit this file if needed (while the program is not running).

## Example Preset Structure

```json
{
  "My High CFG Fix": {
    "type": "DynamicThresholding",
    "settings": {
      "DynamicThresholding": {
        "enabled": true,
        "simple_mode": false,
        "mimic_scale": 12.0,
        "threshold_percentile": 0.95,
        "mimic_mode": "Constant",
        "mimic_scale_min": 0.0,
        "cfg_mode": "Constant",
        "cfg_scale_min": 0.0,
        "sched_val": 1.0,
        "separate_feature_channels": "enable",
        "scaling_startpoint": "MEAN",
        "variability_measure": "AD",
        "interpolate_phi": 1.0
      }
    }
  }
}
```

## Integration with Other Extensions

The Preset Manager uses a callback system that other extensions can integrate with. See the `preset_integration_dt.py` and `preset_integration_lm.py` files for examples of how to add preset support to custom extensions.

## Troubleshooting

- **Presets not saving**: Check that you have write permissions to the `extensions-builtin/preset_manager/presets/` directory
- **Settings not applying**: Make sure the preset contains settings for the extension you're trying to configure
- **Extension not visible**: Ensure the Preset Manager extension is enabled in the Extensions tab

## License

Same license as the main Stable Diffusion WebUI Forge project.
