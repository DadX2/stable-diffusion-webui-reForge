"""
Integration module for DynamicThresholding with Preset Manager.
This file should be imported by forge_dynamic_thresholding.py to enable preset support.
"""
import gradio as gr
from pathlib import Path

# Store references to UI components and their values
_dt_ui_components = {}
_dt_current_values = {}


def get_dynamic_thresholding_values():
    """Get current values from DynamicThresholding UI components"""
    if not _dt_ui_components:
        return {}
    
    values = {}
    try:
        # Read current values from components
        values['enabled'] = _dt_ui_components.get('enabled', {}).get('value', False)
        values['simple_mode'] = _dt_ui_components.get('simple_mode', {}).get('value', False)
        values['mimic_scale'] = _dt_ui_components.get('mimic_scale', {}).get('value', 7.0)
        values['threshold_percentile'] = _dt_ui_components.get('threshold_percentile', {}).get('value', 1.0)
        values['mimic_mode'] = _dt_ui_components.get('mimic_mode', {}).get('value', 'Constant')
        values['mimic_scale_min'] = _dt_ui_components.get('mimic_scale_min', {}).get('value', 0.0)
        values['cfg_mode'] = _dt_ui_components.get('cfg_mode', {}).get('value', 'Constant')
        values['cfg_scale_min'] = _dt_ui_components.get('cfg_scale_min', {}).get('value', 0.0)
        values['sched_val'] = _dt_ui_components.get('sched_val', {}).get('value', 1.0)
        values['separate_feature_channels'] = _dt_ui_components.get('separate_feature_channels', {}).get('value', 'enable')
        values['scaling_startpoint'] = _dt_ui_components.get('scaling_startpoint', {}).get('value', 'MEAN')
        values['variability_measure'] = _dt_ui_components.get('variability_measure', {}).get('value', 'AD')
        values['interpolate_phi'] = _dt_ui_components.get('interpolate_phi', {}).get('value', 1.0)
    except Exception as e:
        print(f"[DT Preset] Error getting values: {e}")
    
    return values


def set_dynamic_thresholding_values(values):
    """Apply values to DynamicThresholding UI components"""
    if not _dt_ui_components or not values:
        return []
    
    updates = []
    try:
        # Create update commands for each component
        if 'enabled' in values:
            updates.append(gr.update(value=values['enabled']))
        else:
            updates.append(gr.update())
            
        if 'simple_mode' in values:
            updates.append(gr.update(value=values['simple_mode']))
        else:
            updates.append(gr.update())
            
        if 'mimic_scale' in values:
            updates.append(gr.update(value=values['mimic_scale']))
        else:
            updates.append(gr.update())
            
        if 'threshold_percentile' in values:
            updates.append(gr.update(value=values['threshold_percentile']))
        else:
            updates.append(gr.update())
            
        if 'mimic_mode' in values:
            updates.append(gr.update(value=values['mimic_mode']))
        else:
            updates.append(gr.update())
            
        if 'mimic_scale_min' in values:
            updates.append(gr.update(value=values['mimic_scale_min']))
        else:
            updates.append(gr.update())
            
        if 'cfg_mode' in values:
            updates.append(gr.update(value=values['cfg_mode']))
        else:
            updates.append(gr.update())
            
        if 'cfg_scale_min' in values:
            updates.append(gr.update(value=values['cfg_scale_min']))
        else:
            updates.append(gr.update())
            
        if 'sched_val' in values:
            updates.append(gr.update(value=values['sched_val']))
        else:
            updates.append(gr.update())
            
        if 'separate_feature_channels' in values:
            updates.append(gr.update(value=values['separate_feature_channels']))
        else:
            updates.append(gr.update())
            
        if 'scaling_startpoint' in values:
            updates.append(gr.update(value=values['scaling_startpoint']))
        else:
            updates.append(gr.update())
            
        if 'variability_measure' in values:
            updates.append(gr.update(value=values['variability_measure']))
        else:
            updates.append(gr.update())
            
        if 'interpolate_phi' in values:
            updates.append(gr.update(value=values['interpolate_phi']))
        else:
            updates.append(gr.update())
            
    except Exception as e:
        print(f"[DT Preset] Error setting values: {e}")
        updates = [gr.update()] * 13  # Return placeholder updates
    
    return updates


def register_dt_component(name, component):
    """Register a UI component for preset management"""
    _dt_ui_components[name] = component


def get_dt_component(name):
    """Get a registered UI component"""
    return _dt_ui_components.get(name)


def integrate_with_preset_manager():
    """
    Integrate DynamicThresholding with the Preset Manager.
    This should be called after the UI is created.
    """
    try:
        from scripts.preset_manager import get_preset_manager, create_preset_integration
        
        manager_class = get_preset_manager()
        
        # Register save callback
        def save_callback():
            values = get_dynamic_thresholding_values()
            if values and values.get('enabled', False):
                return {"DynamicThresholding": values}
            return {}
        
        manager_class.register_save_callback(save_callback)
        
        # Register load callback  
        def load_callback(preset_name, preset_data):
            if "DynamicThresholding" in preset_data:
                values = preset_data["DynamicThresholding"]
                set_dynamic_thresholding_values(values)
                print(f"[DT Preset] Loaded preset '{preset_name}'")
        
        manager_class.register_load_callback(load_callback)
        
        print("[DT Preset] Successfully integrated with Preset Manager")
        return True
        
    except Exception as e:
        print(f"[DT Preset] Integration error: {e}")
        return False
