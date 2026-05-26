import json
import os
import gradio as gr
from modules import scripts, shared, script_callbacks
from pathlib import Path
from typing import Dict, Any, Optional

PRESETS_DIR = Path(__file__).parent.parent / "presets"


class PresetManagerForForge(scripts.Script):
    sorting_priority = 1
    
    # Global storage for preset data and callbacks
    _preset_data = {}
    _load_preset_callbacks = []
    _save_preset_callbacks = []
    
    def __init__(self):
        if not hasattr(self.__class__, '_initialized'):
            self.__class__._initialized = True
            self.__class__.presets_file = PRESETS_DIR / "presets.json"
            self.__class__._preset_data = self.load_presets()
    
    @classmethod
    def load_presets(cls):
        """Load presets from JSON file"""
        if not cls.presets_file.exists():
            cls.save_presets({})
            return {}
        
        try:
            with open(cls.presets_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[PresetManager] Error loading presets: {e}")
            return {}
    
    @classmethod
    def save_presets(cls, presets):
        """Save presets to JSON file"""
        PRESETS_DIR.mkdir(parents=True, exist_ok=True)
        try:
            with open(cls.presets_file, 'w', encoding='utf-8') as f:
                json.dump(presets, f, indent=2, ensure_ascii=False)
            cls._preset_data = presets
            return True
        except Exception as e:
            print(f"[PresetManager] Error saving presets: {e}")
            return False
    
    @classmethod
    def register_load_callback(cls, callback):
        """Register a callback to be called when a preset is loaded"""
        if callback not in cls._load_preset_callbacks:
            cls._load_preset_callbacks.append(callback)
    
    @classmethod
    def register_save_callback(cls, callback):
        """Register a callback to be called when getting current settings for save"""
        if callback not in cls._save_preset_callbacks:
            cls._save_preset_callbacks.append(callback)
    
    @classmethod
    def notify_load(cls, preset_name: str, preset_data: dict):
        """Notify all registered callbacks that a preset was loaded"""
        for callback in cls._load_preset_callbacks:
            try:
                callback(preset_name, preset_data)
            except Exception as e:
                print(f"[PresetManager] Error in load callback: {e}")
    
    @classmethod
    def notify_save(cls) -> dict:
        """Collect current settings from all registered callbacks"""
        combined_settings = {}
        for callback in cls._save_preset_callbacks:
            try:
                settings = callback()
                if settings:
                    combined_settings.update(settings)
            except Exception as e:
                print(f"[PresetManager] Error in save callback: {e}")
        return combined_settings
    
    def title(self):
        return "Preset Manager (DynamicThresholding & LatentModifier)"
    
    def show(self, is_img2img):
        return scripts.AlwaysVisible
    
    def ui(self, *args, **kwargs):
        with gr.Accordion(open=False, label=self.title()):
            gr.Markdown("""
            ### Preset Manager for DynamicThresholding and LatentModifier
            
            Save your current settings as presets and load them later. 
            Presets are saved to disk and persist after restart.
            
            **Usage:**
            1. Configure your DynamicThresholding and/or LatentModifier settings
            2. Enter a preset name and click "Save Current Settings"
            3. To load, select a preset from dropdown and click "Load Selected Preset"
            4. Settings will be applied on the next generation
            """)
            
            with gr.Row():
                preset_name_input = gr.Textbox(
                    label="Preset Name",
                    placeholder="Enter preset name (e.g., 'My Favorite CFG Fix')",
                    info="Name for the new preset"
                )
                preset_type_radio = gr.Radio(
                    label="Preset Type",
                    choices=["DynamicThresholding", "LatentModifier", "Both"],
                    value="Both",
                    info="Which extension's settings to save"
                )
            
            with gr.Row():
                save_button = gr.Button("💾 Save Current Settings as Preset", variant="primary")
                delete_button = gr.Button("🗑️ Delete Selected Preset", variant="stop")
            
            with gr.Row():
                preset_dropdown = gr.Dropdown(
                    label="Load Preset",
                    choices=list(self._preset_data.keys()) if self._preset_data else ["No presets saved"],
                    value=None,
                    allow_custom_value=False,
                    info="Select a preset to load"
                )
                refresh_button = gr.Button("🔄", size="sm", scale=0)
            
            load_button = gr.Button("📂 Load Selected Preset", variant="secondary")
            
            status_text = gr.Textbox(label="Status", interactive=False, lines=2)
            
            # Hidden state to store preset data
            preset_data_state = gr.State({})
            current_preset_state = gr.State(None)
            
            # Event handlers
            def refresh_list():
                self.__class__._preset_data = self.load_presets()
                choices = list(self._preset_data.keys()) if self._preset_data else ["No presets saved"]
                return gr.update(choices=choices, value=None)
            
            def save_preset(name, preset_type):
                if not name or name.strip() == "":
                    return "❌ Error: Please enter a preset name", gr.update()
                
                name = name.strip()
                
                # Collect current settings from registered extensions
                current_settings = self.notify_save()
                
                if not current_settings:
                    return "⚠️ No settings to save. Make sure DynamicThresholding or LatentModifier are enabled.", gr.update()
                
                preset_entry = {
                    "type": preset_type,
                    "settings": current_settings,
                    "created_at": str(Path(self.presets_file).stat().st_mtime)
                }
                
                old_exists = name in self._preset_data
                self._preset_data[name] = preset_entry
                
                if self.save_presets(self._preset_data):
                    choices = list(self._preset_data.keys())
                    msg = f"✅ Preset '{name}' saved successfully!"
                    if old_exists:
                        msg += " (overwritten)"
                    return msg, gr.update(choices=choices)
                else:
                    return "❌ Error saving preset", gr.update()
            
            def delete_preset(selected):
                if selected == "No presets saved" or not selected:
                    return "❌ No preset selected", gr.update(choices=["No presets saved"], value=None)
                
                if selected in self._preset_data:
                    del self._preset_data[selected]
                    self.save_presets(self._preset_data)
                    choices = list(self._preset_data.keys()) if self._preset_data else ["No presets saved"]
                    return f"✅ Preset '{selected}' deleted!", gr.update(choices=choices, value=None)
                return "❌ Preset not found", gr.update()
            
            def load_preset(selected):
                if selected == "No presets saved" or not selected:
                    return "❌ No preset selected", {}, None
                
                if selected in self._preset_data:
                    preset_info = self._preset_data[selected]
                    settings = preset_info.get("settings", {})
                    preset_type = preset_info.get("type", "Both")
                    
                    # Notify callbacks to apply the settings
                    self.notify_load(selected, settings)
                    
                    return f"✅ Preset '{selected}' loaded!\nType: {preset_type}\nSettings will be applied on next generation.", settings, selected
                return "❌ Preset not found", {}, None
            
            def update_status_from_load(status, data, preset_name):
                return status
            
            # Wire up buttons
            refresh_button.click(
                fn=refresh_list,
                inputs=[],
                outputs=[preset_dropdown]
            )
            
            save_button.click(
                fn=save_preset,
                inputs=[preset_name_input, preset_type_radio],
                outputs=[status_text, preset_dropdown]
            )
            
            delete_button.click(
                fn=delete_preset,
                inputs=[preset_dropdown],
                outputs=[status_text, preset_dropdown]
            )
            
            load_result = load_button.click(
                fn=load_preset,
                inputs=[preset_dropdown],
                outputs=[status_text, preset_data_state, current_preset_state]
            )
            
            return [
                preset_name_input, preset_type_radio, preset_dropdown, 
                save_button, delete_button, load_button, refresh_button, 
                status_text, preset_data_state, current_preset_state
            ]
    
    def process(self, p, *script_args, **kwargs):
        """Process is called before generation"""
        pass


# Helper function for extensions to integrate with preset manager
def get_preset_manager():
    """Get the preset manager instance"""
    return PresetManagerForForge


# Auto-load integration helper
def create_preset_integration(extension_name: str, ui_components: dict, get_values_func, set_values_func):
    """
    Helper to integrate an extension with the preset manager.
    
    Args:
        extension_name: Name of the extension (e.g., "DynamicThresholding")
        ui_components: Dict mapping setting names to Gradio components
        get_values_func: Function that returns current values as dict
        set_values_func: Function that takes a dict and applies values to components
    """
    manager_class = get_preset_manager()
    
    # Register save callback
    def save_callback():
        values = get_values_func()
        if values:
            return {extension_name: values}
        return {}
    
    manager_class.register_save_callback(save_callback)
    
    # Register load callback
    def load_callback(preset_name, preset_data):
        if extension_name in preset_data:
            set_values_func(preset_data[extension_name])
    
    manager_class.register_load_callback(load_callback)
    
    return save_callback, load_callback
