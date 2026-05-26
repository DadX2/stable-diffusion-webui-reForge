"""
Integration module for LatentModifier with Preset Manager.
This file should be imported by forge_latent_modifier.py to enable preset support.
"""
import gradio as gr
from pathlib import Path

# Store references to UI components and their values
_lm_ui_components = {}
_lm_current_values = {}


def get_latent_modifier_values():
    """Get current values from LatentModifier UI components"""
    if not _lm_ui_components:
        return {}
    
    values = {}
    try:
        # Sharpness controls
        values['sharpness_enabled'] = _lm_ui_components.get('sharpness_enabled', {}).get('value', False)
        values['sharpness_multiplier'] = _lm_ui_components.get('sharpness_multiplier', {}).get('value', 0.0)
        values['sharpness_method'] = _lm_ui_components.get('sharpness_method', {}).get('value', 'anisotropic')
        values['affect_uncond'] = _lm_ui_components.get('affect_uncond', {}).get('value', 'None')
        
        # Tone controls
        values['tone_enabled'] = _lm_ui_components.get('tone_enabled', {}).get('value', False)
        values['tonemap_multiplier'] = _lm_ui_components.get('tonemap_multiplier', {}).get('value', 0.0)
        values['tonemap_method'] = _lm_ui_components.get('tonemap_method', {}).get('value', 'reinhard')
        values['tonemap_percentile'] = _lm_ui_components.get('tonemap_percentile', {}).get('value', 100.0)
        values['contrast_multiplier'] = _lm_ui_components.get('contrast_multiplier', {}).get('value', 0.0)
        
        # Noise controls
        values['noise_enabled'] = _lm_ui_components.get('noise_enabled', {}).get('value', False)
        values['extra_noise_type'] = _lm_ui_components.get('extra_noise_type', {}).get('value', 'gaussian')
        values['extra_noise_method'] = _lm_ui_components.get('extra_noise_method', {}).get('value', 'add')
        values['extra_noise_multiplier'] = _lm_ui_components.get('extra_noise_multiplier', {}).get('value', 0.0)
        values['extra_noise_lowpass'] = _lm_ui_components.get('extra_noise_lowpass', {}).get('value', 100)
        values['combat_method'] = _lm_ui_components.get('combat_method', {}).get('value', 'subtract')
        values['combat_cfg_drift'] = _lm_ui_components.get('combat_cfg_drift', {}).get('value', 0.0)
        values['rescale_cfg_phi'] = _lm_ui_components.get('rescale_cfg_phi', {}).get('value', 0.0)
        
        # Advanced controls
        values['advanced_enabled'] = _lm_ui_components.get('advanced_enabled', {}).get('value', False)
        values['divisive_norm_size'] = _lm_ui_components.get('divisive_norm_size', {}).get('value', 127)
        values['divisive_norm_multiplier'] = _lm_ui_components.get('divisive_norm_multiplier', {}).get('value', 0.0)
        values['spectral_mod_mode'] = _lm_ui_components.get('spectral_mod_mode', {}).get('value', 'hard_clamp')
        values['spectral_mod_percentile'] = _lm_ui_components.get('spectral_mod_percentile', {}).get('value', 5.0)
        values['spectral_mod_multiplier'] = _lm_ui_components.get('spectral_mod_multiplier', {}).get('value', 0.0)
        
        # Dynamic CFG
        values['dynamic_enabled'] = _lm_ui_components.get('dynamic_enabled', {}).get('value', False)
        values['dyn_cfg_augmentation'] = _lm_ui_components.get('dyn_cfg_augmentation', {}).get('value', 'None')
        
    except Exception as e:
        print(f"[LM Preset] Error getting values: {e}")
    
    return values


def set_latent_modifier_values(values):
    """Apply values to LatentModifier UI components"""
    if not _lm_ui_components or not values:
        return []
    
    updates = []
    try:
        # Sharpness controls (4)
        for key in ['sharpness_enabled', 'sharpness_multiplier', 'sharpness_method', 'affect_uncond']:
            if key in values:
                updates.append(gr.update(value=values[key]))
            else:
                updates.append(gr.update())
        
        # Tone controls (5)
        for key in ['tone_enabled', 'tonemap_multiplier', 'tonemap_method', 'tonemap_percentile', 'contrast_multiplier']:
            if key in values:
                updates.append(gr.update(value=values[key]))
            else:
                updates.append(gr.update())
        
        # Noise controls (8)
        for key in ['noise_enabled', 'extra_noise_type', 'extra_noise_method', 'extra_noise_multiplier', 
                    'extra_noise_lowpass', 'combat_method', 'combat_cfg_drift', 'rescale_cfg_phi']:
            if key in values:
                updates.append(gr.update(value=values[key]))
            else:
                updates.append(gr.update())
        
        # Advanced controls (6)
        for key in ['advanced_enabled', 'divisive_norm_size', 'divisive_norm_multiplier',
                    'spectral_mod_mode', 'spectral_mod_percentile', 'spectral_mod_multiplier']:
            if key in values:
                updates.append(gr.update(value=values[key]))
            else:
                updates.append(gr.update())
        
        # Dynamic CFG (2)
        for key in ['dynamic_enabled', 'dyn_cfg_augmentation']:
            if key in values:
                updates.append(gr.update(value=values[key]))
            else:
                updates.append(gr.update())
            
    except Exception as e:
        print(f"[LM Preset] Error setting values: {e}")
        # Return placeholder updates (25 total)
        updates = [gr.update()] * 25
    
    return updates


def register_lm_component(name, component):
    """Register a UI component for preset management"""
    _lm_ui_components[name] = component


def get_lm_component(name):
    """Get a registered UI component"""
    return _lm_ui_components.get(name)


def integrate_with_preset_manager():
    """
    Integrate LatentModifier with the Preset Manager.
    This should be called after the UI is created.
    """
    try:
        from scripts.preset_manager import get_preset_manager
        
        manager_class = get_preset_manager()
        
        # Register save callback
        def save_callback():
            values = get_latent_modifier_values()
            # Check if any feature is enabled
            has_enabled = any([
                values.get('sharpness_enabled', False),
                values.get('tone_enabled', False),
                values.get('noise_enabled', False),
                values.get('advanced_enabled', False),
                values.get('dynamic_enabled', False)
            ])
            if has_enabled:
                return {"LatentModifier": values}
            return {}
        
        manager_class.register_save_callback(save_callback)
        
        # Register load callback  
        def load_callback(preset_name, preset_data):
            if "LatentModifier" in preset_data:
                values = preset_data["LatentModifier"]
                set_latent_modifier_values(values)
                print(f"[LM Preset] Loaded preset '{preset_name}'")
        
        manager_class.register_load_callback(load_callback)
        
        print("[LM Preset] Successfully integrated with Preset Manager")
        return True
        
    except Exception as e:
        print(f"[LM Preset] Integration error: {e}")
        return False
