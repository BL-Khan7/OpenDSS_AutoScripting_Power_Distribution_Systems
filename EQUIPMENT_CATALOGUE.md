# Equipment Catalogue Documentation

## Overview
This document describes the electrical equipment specifications used in the automated OpenDSS distribution system workflow. The equipment data is based on standard utility specifications and manufacturer data sheets.

## Distribution Substations

### Purpose
Distribution substations step down transmission or sub-transmission voltage (25 kV) to distribution voltage (12.47 kV) to serve neighborhoods and commercial areas.

### Available Sizes

| Type | Capacity | Primary | Secondary | Typical Application |
|------|----------|---------|-----------|---------------------|
| Small | 10 MVA | 25 kV | 12.47 kV | Residential areas, small commercial |
| Medium | 20 MVA | 25 kV | 12.47 kV | Mixed residential/commercial |
| Large | 40 MVA | 25 kV | 12.47 kV | Urban areas, industrial zones |

**Configuration:** Delta-Grounded Wye  
**Impedance:** 7.0-7.5%  
**X/R Ratio:** 8-10

### Selection Criteria
- Calculate total system load in MW
- Add 50% margin for future growth and peak loads
- Select substation with adequate capacity

## Pole-Mounted Distribution Transformers

### Purpose
Single-phase transformers mounted on utility poles to serve 1-30 residential units. These are the most common transformers in residential distribution systems.

### Specifications

| Rating | Primary | Secondary | Efficiency | No-Load Loss | Full-Load Loss | Weight | Typical Application |
|--------|---------|-----------|------------|--------------|----------------|--------|---------------------|
| 10 kVA | 7.2 kV | 240V | 98.0% | 35 W | 145 W | 68 kg | 1-2 residential units |
| 15 kVA | 7.2 kV | 240V | 98.2% | 45 W | 200 W | 86 kg | 2-3 residential units |
| 25 kVA | 7.2 kV | 240V | 98.5% | 60 W | 290 W | 127 kg | 4-6 residential units |
| 37.5 kVA | 7.2 kV | 240V | 98.7% | 75 W | 395 W | 168 kg | 6-10 residential units |
| 50 kVA | 7.2 kV | 240V | 98.8% | 90 W | 500 W | 205 kg | 10-15 residential units |
| 75 kVA | 7.2 kV | 240V | 99.0% | 115 W | 680 W | 286 kg | 15-20 residential units |
| 100 kVA | 7.2 kV | 240V | 99.1% | 140 W | 850 W | 359 kg | 20-30 residential units |

### Key Features
- **Primary Voltage:** 7.2 kV (line-to-neutral from 12.47 kV 3-phase system)
- **Secondary Voltage:** 120/240V split-phase
- **Connection:** Single-phase, grounded-wye
- **Impedance:** 2.5-3.5%
- **Cooling:** Self-cooled (ONAN - Oil Natural Air Natural)

### Loss Characteristics
- **No-load losses:** Core losses (iron losses), constant regardless of load
- **Load losses:** Copper losses in windings, vary with square of load
- **Total losses at full load:** Typically 1.5-2.0% of rating

## Pad-Mounted Transformers

### Purpose
Three-phase transformers installed at ground level in metal enclosures. Used for larger commercial and industrial loads.

### Specifications

| Rating | Primary | Secondary | Phases | Efficiency | No-Load Loss | Full-Load Loss | Weight | Application |
|--------|---------|-----------|--------|------------|--------------|----------------|--------|-------------|
| 150 kVA | 12.47 kV | 208Y/120V | 3 | 98.5% | 270 W | 1950 W | 680 kg | Small commercial |
| 225 kVA | 12.47 kV | 208Y/120V | 3 | 98.7% | 350 W | 2600 W | 880 kg | Medium commercial |
| 300 kVA | 12.47 kV | 208Y/120V | 3 | 98.8% | 430 W | 3300 W | 1090 kg | Large commercial |
| 500 kVA | 12.47 kV | 208Y/120V | 3 | 99.0% | 630 W | 5000 W | 1590 kg | Industrial |
| 750 kVA | 12.47 kV | 480Y/277V | 3 | 99.1% | 840 W | 6900 W | 2130 kg | Large industrial |
| 1000 kVA | 12.47 kV | 480Y/277V | 3 | 99.2% | 1050 W | 8800 W | 2680 kg | Industrial facility |
| 1500 kVA | 12.47 kV | 480Y/277V | 3 | 99.3% | 1450 W | 12500 W | 3630 kg | Very large industrial |
| 2000 kVA | 12.47 kV | 480Y/277V | 3 | 99.3% | 1850 W | 16000 W | 4540 kg | Industrial complex |
| 2500 kVA | 12.47 kV | 480Y/277V | 3 | 99.4% | 2200 W | 19500 W | 5440 kg | Large complex |

### Key Features
- **Primary Voltage:** 12.47 kV (3-phase)
- **Secondary Voltages:** 
  - 208Y/120V for commercial (loads ≤500 kVA)
  - 480Y/277V for industrial (loads >500 kVA)
- **Connection:** Delta primary, Wye secondary
- **Impedance:** 4.5-6.0%
- **Cooling:** Self-cooled (ONAN)

## Conductors

### Primary Distribution Conductors (Overhead)

| Type | Ampacity | Resistance (Ω/km) | Reactance (Ω/km) | GMR (m) | Diameter (mm) | Typical Use |
|------|----------|-------------------|------------------|---------|---------------|-------------|
| 336.4 kcmil ACSR (Linnet) | 530 A | 0.170 | 0.413 | 0.00814 | 18.29 | Main feeder, urban |
| 4/0 AWG ACSR (Penguin) | 340 A | 0.395 | 0.438 | 0.00629 | 13.26 | Distribution feeder, suburban |
| 2/0 AWG ACSR (Raven) | 230 A | 0.628 | 0.463 | 0.00498 | 10.55 | Light feeder, rural |

**Material:** ACSR (Aluminum Conductor Steel Reinforced)  
**Configuration:** Overhead, horizontal or vertical spacing  
**Typical Spacing:** 0.6-1.2 m between phases

### Secondary Service Conductors (Overhead Triplex)

| Type | Ampacity | Resistance (Ω/km) | Reactance (Ω/km) | Typical Use |
|------|----------|-------------------|------------------|-------------|
| 1/0 AWG Triplex | 175 A | 0.628 | 0.075 | Residential service drop |
| #2 AWG Triplex | 115 A | 1.00 | 0.085 | Light residential service |
| #4 AWG Triplex | 85 A | 1.59 | 0.095 | Small residential service |

**Material:** Aluminum, insulated  
**Configuration:** Two insulated phase conductors twisted around bare neutral  
**Voltage:** 120/240V single-phase

## Transformer Selection Logic

### Load Diversity Factors
The system applies diversity factors to account for the fact that not all loads peak simultaneously:

- **Residential:** 0.4 (40% diversity) - Homes have different usage patterns
- **Commercial:** 0.7 (70% diversity) - More coincident than residential
- **Industrial:** 0.9 (90% diversity) - Continuous operation

### Sizing Methodology
1. Calculate total connected load (kW)
2. Apply diversity factor based on load type
3. Convert to kVA (assume 0.95 power factor)
4. Add 25% safety margin
5. Select next larger standard transformer size

### Example
For 150 kW residential load:
- Peak load = 150 kW × 0.4 = 60 kW
- Required kVA = 60 / 0.95 = 63.2 kVA
- With margin = 63.2 × 1.25 = 79 kVA
- **Selected:** 100 kVA pole-mounted transformer

## Loss Calculations

### Transformer Losses
Total losses consist of two components:

1. **No-load losses (core losses):**
   - Constant, independent of load
   - Due to magnetization of core
   - Typically 0.2-0.5% of rating

2. **Load losses (copper losses):**
   - Vary with square of load current
   - Loss_load = Loss_rated × (Load/Rating)²
   - Typically 1.0-1.5% at full load

### Example Calculation
50 kVA transformer serving 35 kW load:
- Loading = 35/0.95 = 36.8 kVA → 74% load
- No-load loss = 90 W = 0.090 kW (constant)
- Load loss = 500 W × (0.74)² = 274 W = 0.274 kW
- Total loss = 0.090 + 0.274 = 0.364 kW (1.04% of load)

### System-Wide Losses
For a complete distribution system:
- **Substation transformer:** 0.5-1.0% loss
- **Primary distribution lines:** 1-3% loss
- **Distribution transformers:** 1-2% loss
- **Secondary service lines:** 0.5-1% loss
- **Total system losses:** 3-7% typical range

**Target:** Well-designed systems achieve 3-5% total losses

## OpenDSS Implementation

### Transformer Model
```
New Transformer.Xfm_1 Phases=1 Windings=2 XHL=2.8
~ Wdg=1 Bus=Primary.1.0 Conn=LN kV=7.2 kVA=50 %R=0.85 %LoadLoss=0.0100
~ Wdg=2 Bus=Secondary.1.0 Conn=LN kV=0.12 kVA=50 %R=0.85 %LoadLoss=0.0100
```

**Parameters:**
- `XHL`: Percent impedance (leakage reactance)
- `%R`: Percent resistance
- `%LoadLoss`: Percent load loss at rated current

### Line Model
```
New Line.Feeder_1 Bus1=N1.1.2.3 Bus2=N2.1.2.3 Phases=3
~ LineCode=Primary_OH Length=0.5 Units=km
```

**LineCode Definition:**
```
New Linecode.Primary_OH nphases=3 
~ R1=0.395 X1=0.438 R0=1.185 X0=1.314 
~ C1=3.4 C0=1.6 Units=km
```

## References
- IEEE C57.12.20: Standard for Overhead-Type Distribution Transformers
- IEEE C57.12.34: Standard for Pad-Mounted Transformers
- ANSI C84.1: Electric Power Systems and Equipment - Voltage Ratings
- Utility company specifications and manufacturer data sheets

## Usage in Workflow

The equipment catalogue is automatically used by the grid synthesis script (`02_synthesize_grid.py`):

1. **Substation selection:** Based on total system load
2. **Transformer selection:** Based on clustered building loads
3. **Conductor selection:** Based on feeder type and location
4. **Loss modeling:** Using actual manufacturer loss data

All equipment specifications are stored in `src/equipment_catalogue.py` and can be customized for specific utility standards or regional requirements.
