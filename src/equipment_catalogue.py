"""
Electrical Equipment Catalogue
Contains specifications for distribution substations and transformers
Based on standard utility equipment data
"""

# ============================================================================
# DISTRIBUTION SUBSTATION SPECIFICATIONS
# ============================================================================

SUBSTATIONS = {
    'small': {
        'name': 'Small Distribution Substation',
        'capacity_mva': 10.0,
        'primary_voltage_kv': 25.0,  # Sub-transmission
        'secondary_voltage_kv': 12.47,  # Distribution
        'configuration': 'Delta-Grounded Wye',
        'impedance_percent': 7.5,
        'x_r_ratio': 8.0,
        'suitable_for': 'Residential areas, small commercial'
    },
    'medium': {
        'name': 'Medium Distribution Substation',
        'capacity_mva': 20.0,
        'primary_voltage_kv': 25.0,
        'secondary_voltage_kv': 12.47,
        'configuration': 'Delta-Grounded Wye',
        'impedance_percent': 7.5,
        'x_r_ratio': 8.0,
        'suitable_for': 'Mixed residential/commercial areas'
    },
    'large': {
        'name': 'Large Distribution Substation',
        'capacity_mva': 40.0,
        'primary_voltage_kv': 25.0,
        'secondary_voltage_kv': 12.47,
        'configuration': 'Delta-Grounded Wye',
        'impedance_percent': 7.0,
        'x_r_ratio': 10.0,
        'suitable_for': 'Urban areas, industrial zones'
    }
}

# ============================================================================
# POLE-MOUNTED DISTRIBUTION TRANSFORMERS (SECONDARY)
# ============================================================================
# Standard single-phase transformers for residential service
# Primary: 7.2 kV (line-to-neutral from 12.47 kV system)
# Secondary: 120/240V split-phase

POLE_TRANSFORMERS = {
    # Small residential - Single houses or duplexes
    '10kVA': {
        'rating_kva': 10,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,  # 120/240V split-phase
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 2.5,
        'efficiency_percent': 98.0,
        'no_load_loss_w': 35,
        'load_loss_w': 145,
        'weight_kg': 68,
        'typical_application': '1-2 residential units'
    },
    '15kVA': {
        'rating_kva': 15,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 2.5,
        'efficiency_percent': 98.2,
        'no_load_loss_w': 45,
        'load_loss_w': 200,
        'weight_kg': 86,
        'typical_application': '2-3 residential units'
    },
    '25kVA': {
        'rating_kva': 25,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 2.8,
        'efficiency_percent': 98.5,
        'no_load_loss_w': 60,
        'load_loss_w': 290,
        'weight_kg': 127,
        'typical_application': '4-6 residential units'
    },
    '37.5kVA': {
        'rating_kva': 37.5,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 3.0,
        'efficiency_percent': 98.7,
        'no_load_loss_w': 75,
        'load_loss_w': 395,
        'weight_kg': 168,
        'typical_application': '6-10 residential units'
    },
    '50kVA': {
        'rating_kva': 50,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 3.0,
        'efficiency_percent': 98.8,
        'no_load_loss_w': 90,
        'load_loss_w': 500,
        'weight_kg': 205,
        'typical_application': '10-15 residential units'
    },
    '75kVA': {
        'rating_kva': 75,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 3.2,
        'efficiency_percent': 99.0,
        'no_load_loss_w': 115,
        'load_loss_w': 680,
        'weight_kg': 286,
        'typical_application': '15-20 residential units, small commercial'
    },
    '100kVA': {
        'rating_kva': 100,
        'primary_voltage_kv': 7.2,
        'secondary_voltage_v': 240,
        'phases': 1,
        'connection': 'Single-phase',
        'impedance_percent': 3.5,
        'efficiency_percent': 99.1,
        'no_load_loss_w': 140,
        'load_loss_w': 850,
        'weight_kg': 359,
        'typical_application': '20-30 residential units, commercial'
    }
}

# ============================================================================
# PAD-MOUNTED TRANSFORMERS (LARGER LOADS)
# ============================================================================
# Three-phase transformers for commercial/industrial areas
# Primary: 12.47 kV (3-phase)
# Secondary: 208Y/120V or 480Y/277V

PAD_TRANSFORMERS = {
    '150kVA': {
        'rating_kva': 150,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 208,  # 208Y/120V
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 4.5,
        'efficiency_percent': 98.5,
        'no_load_loss_w': 270,
        'load_loss_w': 1950,
        'weight_kg': 680,
        'typical_application': 'Small commercial building'
    },
    '225kVA': {
        'rating_kva': 225,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 208,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 4.5,
        'efficiency_percent': 98.7,
        'no_load_loss_w': 350,
        'load_loss_w': 2600,
        'weight_kg': 880,
        'typical_application': 'Medium commercial building'
    },
    '300kVA': {
        'rating_kva': 300,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 208,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 5.0,
        'efficiency_percent': 98.8,
        'no_load_loss_w': 430,
        'load_loss_w': 3300,
        'weight_kg': 1090,
        'typical_application': 'Large commercial, small industrial'
    },
    '500kVA': {
        'rating_kva': 500,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 208,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 5.5,
        'efficiency_percent': 99.0,
        'no_load_loss_w': 630,
        'load_loss_w': 5000,
        'weight_kg': 1590,
        'typical_application': 'Large commercial, industrial'
    },
    '750kVA': {
        'rating_kva': 750,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 480,  # 480Y/277V for larger loads
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 5.75,
        'efficiency_percent': 99.1,
        'no_load_loss_w': 840,
        'load_loss_w': 6900,
        'weight_kg': 2130,
        'typical_application': 'Industrial facility'
    },
    '1000kVA': {
        'rating_kva': 1000,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 480,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 6.0,
        'efficiency_percent': 99.2,
        'no_load_loss_w': 1050,
        'load_loss_w': 8800,
        'weight_kg': 2680,
        'typical_application': 'Large industrial facility'
    },
    '1500kVA': {
        'rating_kva': 1500,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 480,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 6.0,
        'efficiency_percent': 99.3,
        'no_load_loss_w': 1450,
        'load_loss_w': 12500,
        'weight_kg': 3630,
        'typical_application': 'Very large industrial'
    },
    '2000kVA': {
        'rating_kva': 2000,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 480,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 6.0,
        'efficiency_percent': 99.3,
        'no_load_loss_w': 1850,
        'load_loss_w': 16000,
        'weight_kg': 4540,
        'typical_application': 'Industrial complex'
    },
    '2500kVA': {
        'rating_kva': 2500,
        'primary_voltage_kv': 12.47,
        'secondary_voltage_v': 480,
        'phases': 3,
        'connection': 'Delta-Wye',
        'impedance_percent': 6.0,
        'efficiency_percent': 99.4,
        'no_load_loss_w': 2200,
        'load_loss_w': 19500,
        'weight_kg': 5440,
        'typical_application': 'Large industrial complex'
    }
}

# ============================================================================
# CONDUCTOR SPECIFICATIONS
# ============================================================================

CONDUCTORS = {
    'primary': {
        '336_ACSR': {
            'name': '336.4 kcmil ACSR (Linnet)',
            'ampacity': 530,
            'resistance_ohm_per_km': 0.170,
            'reactance_ohm_per_km': 0.413,
            'gmr_meters': 0.00814,
            'diameter_mm': 18.29,
            'typical_use': 'Main feeder, urban'
        },
        '4/0_ACSR': {
            'name': '4/0 AWG ACSR (Penguin)',
            'ampacity': 340,
            'resistance_ohm_per_km': 0.395,
            'reactance_ohm_per_km': 0.438,
            'gmr_meters': 0.00629,
            'diameter_mm': 13.26,
            'typical_use': 'Distribution feeder, suburban'
        },
        '2/0_ACSR': {
            'name': '2/0 AWG ACSR (Raven)',
            'ampacity': 230,
            'resistance_ohm_per_km': 0.628,
            'reactance_ohm_per_km': 0.463,
            'gmr_meters': 0.00498,
            'diameter_mm': 10.55,
            'typical_use': 'Light feeder, rural'
        }
    },
    'secondary': {
        '1/0_triplex': {
            'name': '1/0 AWG Triplex',
            'ampacity': 175,
            'resistance_ohm_per_km': 0.628,
            'reactance_ohm_per_km': 0.075,
            'typical_use': 'Residential service drop'
        },
        '2_triplex': {
            'name': '#2 AWG Triplex',
            'ampacity': 115,
            'resistance_ohm_per_km': 1.00,
            'reactance_ohm_per_km': 0.085,
            'typical_use': 'Light residential service'
        },
        '4_triplex': {
            'name': '#4 AWG Triplex',
            'ampacity': 85,
            'resistance_ohm_per_km': 1.59,
            'reactance_ohm_per_km': 0.095,
            'typical_use': 'Small residential service'
        }
    }
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def select_transformer_by_load(total_load_kw, load_type='residential'):
    """
    Select appropriate transformer based on total connected load
    
    Args:
        total_load_kw: Total connected load in kW
        load_type: 'residential', 'commercial', or 'industrial'
    
    Returns:
        dict: Transformer specifications
    """
    # Apply diversity factor
    diversity_factors = {
        'residential': 0.4,  # Residential loads don't peak simultaneously
        'commercial': 0.7,   # Commercial more coincident
        'industrial': 0.9    # Industrial runs continuously
    }
    
    diversity = diversity_factors.get(load_type, 0.5)
    peak_load_kw = total_load_kw * diversity
    
    # Convert to kVA (assume 0.95 power factor)
    required_kva = peak_load_kw / 0.95
    
    # Add 25% margin for safety
    required_kva *= 1.25
    
    # Select from pole transformers for residential/small loads
    if load_type == 'residential' or required_kva < 150:
        for size, specs in POLE_TRANSFORMERS.items():
            if specs['rating_kva'] >= required_kva:
                return specs
    
    # Select from pad-mounted for larger loads
    for size, specs in PAD_TRANSFORMERS.items():
        if specs['rating_kva'] >= required_kva:
            return specs
    
    # If still too large, return largest available
    return PAD_TRANSFORMERS['2500kVA']


def get_transformer_impedance(rating_kva, impedance_percent):
    """
    Calculate transformer impedance in ohms
    
    Args:
        rating_kva: Transformer rating in kVA
        impedance_percent: Impedance as percentage
    
    Returns:
        tuple: (R, X) resistance and reactance in ohms (secondary side)
    """
    # Typical X/R ratio for distribution transformers
    x_r_ratio = 3.0
    
    # Base impedance on secondary side (120V base)
    z_base = (0.12 ** 2) / (rating_kva / 1000)  # V^2 / kVA in kΩ
    
    # Impedance in per-unit
    z_pu = impedance_percent / 100
    
    # Calculate R and X
    z_ohms = z_pu * z_base * 1000  # Convert to ohms
    
    # Split into R and X based on X/R ratio
    r_ohms = z_ohms / (1 + x_r_ratio**2)**0.5
    x_ohms = r_ohms * x_r_ratio
    
    return r_ohms, x_ohms


def estimate_transformer_losses(rating_kva, load_kw, efficiency_percent=None, 
                                no_load_loss_w=None, load_loss_w=None):
    """
    Estimate transformer losses based on loading
    
    Args:
        rating_kva: Transformer rating in kVA
        load_kw: Actual load in kW
        efficiency_percent: Transformer efficiency (optional)
        no_load_loss_w: No-load losses in watts (optional)
        load_loss_w: Full-load losses in watts (optional)
    
    Returns:
        tuple: (no_load_losses_kw, load_losses_kw, total_losses_kw)
    """
    # Convert load to kVA (assume 0.95 pf)
    load_kva = load_kw / 0.95
    
    # Calculate loading percentage
    loading_pct = load_kva / rating_kva if rating_kva > 0 else 0
    
    # If specific losses provided, use them
    if no_load_loss_w and load_loss_w:
        no_load_kw = no_load_loss_w / 1000
        # Load losses vary with square of loading
        load_kw = (load_loss_w / 1000) * (loading_pct ** 2)
        total_kw = no_load_kw + load_kw
        
        return no_load_kw, load_kw, total_kw
    
    # Otherwise estimate from efficiency
    if efficiency_percent:
        eff = efficiency_percent / 100
        total_losses_kw = load_kw * ((1 - eff) / eff)
        
        # Split roughly 40% no-load, 60% load losses
        no_load_kw = total_losses_kw * 0.4
        load_kw = total_losses_kw * 0.6
        
        return no_load_kw, load_kw, total_losses_kw
    
    # Default estimation: 1-2% losses at full load
    total_losses_kw = load_kw * 0.015
    return 0, total_losses_kw, total_losses_kw


def select_substation(total_load_mw):
    """
    Select appropriate substation size based on total load
    
    Args:
        total_load_mw: Total system load in MW
    
    Returns:
        dict: Substation specifications
    """
    # Add 50% margin for future growth and peak loads
    required_mva = total_load_mw * 1.5 / 0.95  # Assume 0.95 pf
    
    if required_mva <= 10:
        return SUBSTATIONS['small']
    elif required_mva <= 20:
        return SUBSTATIONS['medium']
    else:
        return SUBSTATIONS['large']


if __name__ == "__main__":
    # Example usage
    print("=== Transformer Selection Example ===")
    load_kw = 150
    xfm = select_transformer_by_load(load_kw, 'residential')
    print(f"For {load_kw} kW residential load:")
    print(f"  Selected: {xfm['rating_kva']} kVA transformer")
    print(f"  Application: {xfm['typical_application']}")
    print(f"  Efficiency: {xfm['efficiency_percent']}%")
    
    print("\n=== Loss Calculation Example ===")
    no_load, load_loss, total = estimate_transformer_losses(
        rating_kva=50, 
        load_kw=35,
        no_load_loss_w=90,
        load_loss_w=500
    )
    print(f"50 kVA transformer at 35 kW load:")
    print(f"  No-load losses: {no_load:.3f} kW")
    print(f"  Load losses: {load_loss:.3f} kW")
    print(f"  Total losses: {total:.3f} kW ({total/35*100:.2f}%)")
