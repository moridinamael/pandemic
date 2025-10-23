# Enhanced Epidemiological Model

## Overview
This is a significantly enhanced pandemic simulation model that has been upgraded from a basic SIR (Susceptible-Infected-Recovered) model to a comprehensive SEIR model with multiple realistic features.

## Key Enhancements

### 1. SEIR Model Structure
**Previous:** Simple SIR model (Susceptible → Infected → Recovered)
**Enhanced:** SEIR model with additional states:
- **Susceptible (S):** White - Can be infected
- **Exposed (E):** Yellow - Infected but not yet infectious (incubation period)
- **Infected (I):** Red/Pink/Violet/Orange - Actively infectious
- **Recovered (R):** Blue - Immune (temporarily)
- **Dead (D):** Black - Deceased

### 2. Age Demographics
Agents are stratified into three age groups with realistic population distribution:
- **Young (0-19):** 25% of population
- **Adult (20-64):** 60% of population
- **Elderly (65+):** 15% of population

Each age group has different:
- Asymptomatic rates (Young: 50%, Adult: 30%, Elderly: 15%)
- Disease severity distributions
- Mortality rates

### 3. Incubation Period
- Mean incubation: 5 days (SD: 2 days)
- During incubation (Exposed state), agents are infected but not yet contagious
- Provides more realistic disease progression timeline

### 4. Asymptomatic Cases
- Age-dependent probability of asymptomatic infection
- Asymptomatic agents (Pink):
  - Are 50% less infectious than symptomatic cases
  - Less likely to be detected and quarantined
  - Cannot die from the disease

### 5. Disease Severity Levels
Five severity levels with age-dependent distributions:
1. **Asymptomatic:** No symptoms, cannot die
2. **Mild:** Minor symptoms, very low mortality
3. **Moderate:** Noticeable symptoms, low mortality
4. **Severe:** Requires hospitalization (Orange when hospitalized)
5. **Critical:** Requires ICU care

Mortality rates increase significantly with:
- Age (elderly have 10-50x higher mortality)
- Severity level
- Lack of hospital/ICU capacity (3-5x multiplier)

### 6. Viral Load Dynamics
Realistic transmission probability based on disease progression:
- Transmission increases during first 5 days (peak viral load)
- Exponentially decays after day 5
- More realistic than constant transmission rate

Formula:
```
transmission_prob = base_prob × viral_load × (1 - immunity) × compliance_factor
```

### 7. Hospital and ICU Capacity
- **Hospital beds:** 5 per 100 people
- **ICU beds:** 1 per 100 people
- Severe cases require hospitalization
- Critical cases require ICU
- Mortality increases 3-5x if capacity exceeded

### 8. Immunity Waning
- Recovered individuals have full immunity initially
- Immunity decays with half-life of 180 days (6 months)
- When immunity drops below 10%, agents become susceptible again
- Enables realistic reinfection dynamics

### 9. Quarantine Compliance
- Testing probability: 1% per day
- Only 80% of tested positive cases comply with quarantine
- Quarantined agents (Violet) have 90% reduced contact rate
- Non-compliant agents continue normal movement

### 10. Contact Tracing
- 30% probability of tracing contacts when infection detected
- Enables targeted quarantine of exposed individuals
- Helps control disease spread

## Visual Color Coding

| Color | State | Description |
|-------|-------|-------------|
| White | Susceptible | Can be infected |
| Yellow | Exposed | Incubating, not yet infectious |
| Red | Infected (Symptomatic) | Actively infectious with symptoms |
| Pink | Infected (Asymptomatic) | Actively infectious without symptoms |
| Violet | Quarantined | Detected and isolated |
| Orange | Hospitalized | Severe/critical case in hospital |
| Blue | Recovered | Immune (temporarily) |
| Black | Dead | Deceased |
| Green | Boundary | Simulation boundary markers |

## Simulation Parameters

### Disease Parameters
- Base transmission probability: 5% per contact
- Contagion distance: 10 units
- Mean infectious period: 10 days (SD: 3 days)
- Incubation period: 5 days (SD: 2 days)

### Simulation Settings
- Population: 100 agents
- Initial infection rate: 5%
- Simulation duration: 50 days
- Time steps: 100 per day
- Update frequency: 0.01 seconds per step

### Hospital Capacity
- Hospital beds: 5 (5% of population)
- ICU beds: 1 (1% of population)

## Statistical Output

The simulation prints daily statistics in the format:
```
Day X: S=# E=# I=# R=# D=# | Hosp=#/# ICU=#/# | Total Infected=#
```

Where:
- **S:** Currently susceptible
- **E:** Currently exposed (incubating)
- **I:** Currently infected (infectious)
- **R:** Currently recovered
- **D:** Total deaths (cumulative)
- **Hosp:** Currently hospitalized / Total capacity
- **ICU:** Currently in ICU / Total ICU capacity
- **Total Infected:** Cumulative infections

## Comparison with Original Model

| Feature | Original Model | Enhanced Model |
|---------|---------------|----------------|
| Disease States | 3 (S, I, R) | 5 (S, E, I, R, D) |
| Incubation Period | No | Yes (5 days) |
| Age Groups | No | 3 groups with different risks |
| Asymptomatic Cases | No | Yes (age-dependent) |
| Disease Severity | No | 5 levels |
| Hospitalization | No | Yes (with capacity limits) |
| Mortality | No | Yes (age and severity dependent) |
| Viral Load Dynamics | No | Yes (peaks day 5) |
| Immunity Waning | No | Yes (6-month half-life) |
| Quarantine Compliance | Binary | Probabilistic (80%) |
| Contact Tracing | No | Yes (30% success rate) |
| Transmission Model | Constant | Dynamic (viral load based) |

## Usage

To run the simulation:
```python
python pandemic_models.py
```

The simulation will:
1. Create a GUI window with animated agents
2. Run for 50 simulated days (5000 time steps)
3. Print daily statistics to console
4. Show visual representation of disease spread

## Model Validation Features

The enhanced model implements several epidemiologically realistic features:

1. **Presymptomatic transmission:** Exposed individuals can become infectious before symptoms appear
2. **Age-stratified risk:** Mortality and severity match real-world age distributions
3. **Healthcare capacity effects:** Overwhelmed hospitals increase mortality
4. **Heterogeneous transmission:** Asymptomatic and quarantined individuals transmit differently
5. **Immunity dynamics:** Realistic waning immunity enables reinfection
6. **Behavioral variation:** Not everyone complies with quarantine

These features make the model suitable for exploring:
- Effect of testing rates on epidemic control
- Impact of hospital capacity on mortality
- Value of contact tracing programs
- Importance of quarantine compliance
- Age-targeted intervention strategies
- Long-term endemic equilibrium with immunity waning

## Future Enhancement Possibilities

1. **Vaccination:** Add vaccine rollout and efficacy modeling
2. **Multiple strains:** Different variants with varying transmissibility
3. **Social network structure:** Non-random contact patterns
4. **Seasonal effects:** Time-varying transmission rates
5. **Non-pharmaceutical interventions:** Masks, social distancing policies
6. **Spatial heterogeneity:** Different infection rates in different zones
7. **Superspreader events:** Location-based mass transmission events
8. **Healthcare worker modeling:** Special population with high exposure

## Technical Notes

- Written in Python 3
- Uses Tkinter for visualization
- Agent-based model with discrete time steps
- Stochastic (random) processes for disease progression
- Approximately 100 simulation steps = 1 day
- Each agent is independently tracked with detailed state

## References

The enhanced model incorporates epidemiological concepts from:
- Standard SEIR modeling framework
- COVID-19 pandemic research (2020-2023)
- Age-stratified mortality data
- Hospital capacity impact studies
- Immunity waning research

## License

Original code by Matt and mfreeman (2019)
Enhanced version (2025) - Same license as original
