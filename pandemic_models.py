# -*- coding: utf-8 -*-
"""
Enhanced Epidemiological Pandemic Model
Implements SEIR model with:
- Age demographics (Young, Adult, Elderly)
- Incubation period (Exposed state)
- Asymptomatic cases
- Disease severity levels (Mild, Moderate, Severe, Critical)
- Hospitalization and mortality tracking
- Viral load-based transmission
- Immunity waning
- Variable quarantine compliance
- Contact tracing

Original created: Sat Mar 23 22:29:46 2019
Enhanced: Oct 2025

@author: Matt, mfreeman
"""

import math
import time
from PIL import ImageGrab
import random
from tkinter import *
import numpy as np

def draw_circle(r,xcenter,ycenter):
    yarray,xarray = [],[]
    for xx in range(int(-1.0*r),r+1):
        xarray.append(xx+xcenter)
        yarray.append(math.sqrt(r*r-xx*xx)+ycenter)

    for xx in reversed(range(int(-1.0*r),r+1)):
        xarray.append(xx+xcenter)
        yarray.append(-1.0*math.sqrt(r*r-xx*xx)+ycenter)

    return list(zip(xarray,yarray))



def rotate_pivot(pointx,pointy,pivotx,pivoty,angle):
    s = math.sin(angle)
    c = math.cos(angle)
    xshift = pointx-pivotx
    yshift = pointy-pivoty
    xnew   = xshift*c - yshift*s
    ynew   = xshift*s + yshift*c
    newpoint_x = xnew+pivotx
    newpoint_y = ynew+pivoty
    return newpoint_x,newpoint_y

def move_straight(pointx,pointy,vx,vy,sidebounce,topbounce):
    if topbounce == True:
        vy = -vy
    if sidebounce == True:
        vx = -vx

    xshift = pointx-vx
    yshift = pointy-vy
    return xshift,yshift,vx,vy

# Disease parameters for enhanced SEIR model
class DiseaseParams:
    """Enhanced disease parameters with age stratification"""

    # Age groups
    AGE_YOUNG = 0   # 0-19 years
    AGE_ADULT = 1   # 20-64 years
    AGE_ELDERLY = 2 # 65+ years

    # Disease states
    STATE_SUSCEPTIBLE = 0
    STATE_EXPOSED = 1      # Incubation period
    STATE_INFECTED = 2     # Infectious
    STATE_RECOVERED = 3
    STATE_DEAD = 4

    # Severity levels
    SEVERITY_ASYMPTOMATIC = 0
    SEVERITY_MILD = 1
    SEVERITY_MODERATE = 2
    SEVERITY_SEVERE = 3      # Requires hospitalization
    SEVERITY_CRITICAL = 4    # Requires ICU

    # Base transmission parameters
    BASE_TRANSMISSION_PROB = 0.05  # Base probability per contact
    CONTAGION_DIST = 10.0

    # Incubation period (days, converted to simulation steps)
    INCUBATION_MEAN = 5.0
    INCUBATION_STD = 2.0

    # Infectious period (days)
    INFECTIOUS_MEAN = 10.0
    INFECTIOUS_STD = 3.0

    # Viral load curve (affects transmission probability over disease course)
    @staticmethod
    def viral_load_curve(days_since_infection):
        """Returns relative viral load (0-1) based on days since infection
        Peaks around day 5, decreases afterwards"""
        peak_day = 5.0
        if days_since_infection < peak_day:
            return days_since_infection / peak_day
        else:
            # Exponential decay after peak
            return math.exp(-(days_since_infection - peak_day) / 7.0)

    # Age-based asymptomatic probability
    ASYMPTOMATIC_PROB = {
        AGE_YOUNG: 0.50,    # 50% of young people are asymptomatic
        AGE_ADULT: 0.30,    # 30% of adults
        AGE_ELDERLY: 0.15   # 15% of elderly
    }

    # Age-based severity distribution (for symptomatic cases)
    SEVERITY_DISTRIBUTION = {
        AGE_YOUNG: [0.0, 0.85, 0.12, 0.025, 0.005],   # [asymp, mild, mod, severe, critical]
        AGE_ADULT: [0.0, 0.70, 0.20, 0.08, 0.02],
        AGE_ELDERLY: [0.0, 0.40, 0.30, 0.20, 0.10]
    }

    # Age-based mortality rates (by severity)
    MORTALITY_RATE = {
        (AGE_YOUNG, SEVERITY_ASYMPTOMATIC): 0.0,
        (AGE_YOUNG, SEVERITY_MILD): 0.0001,
        (AGE_YOUNG, SEVERITY_MODERATE): 0.001,
        (AGE_YOUNG, SEVERITY_SEVERE): 0.01,
        (AGE_YOUNG, SEVERITY_CRITICAL): 0.05,

        (AGE_ADULT, SEVERITY_ASYMPTOMATIC): 0.0,
        (AGE_ADULT, SEVERITY_MILD): 0.0005,
        (AGE_ADULT, SEVERITY_MODERATE): 0.005,
        (AGE_ADULT, SEVERITY_SEVERE): 0.05,
        (AGE_ADULT, SEVERITY_CRITICAL): 0.15,

        (AGE_ELDERLY, SEVERITY_ASYMPTOMATIC): 0.0,
        (AGE_ELDERLY, SEVERITY_MILD): 0.01,
        (AGE_ELDERLY, SEVERITY_MODERATE): 0.05,
        (AGE_ELDERLY, SEVERITY_SEVERE): 0.20,
        (AGE_ELDERLY, SEVERITY_CRITICAL): 0.50
    }

    # Immunity waning parameters (days until 50% of immunity lost)
    IMMUNITY_HALFLIFE = 180.0  # 6 months

    # Testing and quarantine parameters
    DAILY_TEST_PROB = 0.01
    QUARANTINE_COMPLIANCE = 0.80  # 80% of people comply with quarantine
    CONTACT_TRACING_PROB = 0.30   # 30% chance to trace contacts

    # Hospital capacity (per 100 people)
    HOSPITAL_BEDS_PER_100 = 5
    ICU_BEDS_PER_100 = 1


class Agent:
    """Enhanced agent with detailed disease state tracking"""

    def __init__(self, agent_id, x, y, vx, vy, age_group, obj):
        self.id = agent_id
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.age_group = age_group
        self.obj = obj

        # Disease state
        self.state = DiseaseParams.STATE_SUSCEPTIBLE
        self.severity = None

        # Timers (in simulation steps, ~100 steps per day)
        self.exposure_timer = 0.0
        self.infection_timer = 0.0
        self.immunity_level = 0.0  # 0 = no immunity, 1 = full immunity

        # Incubation and infectious periods (randomized per agent)
        self.incubation_period = 0.0
        self.infectious_period = 0.0

        # Tracking
        self.is_asymptomatic = False
        self.is_quarantined = False
        self.is_hospitalized = False
        self.is_in_icu = False
        self.days_since_infection = 0.0

        # Contact tracing
        self.traced_contacts = []
        self.quarantine_compliance = random.random() < DiseaseParams.QUARANTINE_COMPLIANCE


def calculate_transmission_prob(infected_agent, susceptible_agent, base_prob):
    """Calculate transmission probability based on multiple factors"""

    # Base probability modified by viral load
    viral_load = DiseaseParams.viral_load_curve(infected_agent.days_since_infection)
    prob = base_prob * viral_load

    # Asymptomatic cases are less infectious (50% reduction)
    if infected_agent.is_asymptomatic:
        prob *= 0.5

    # Immunity reduces susceptibility
    prob *= (1.0 - susceptible_agent.immunity_level)

    # Quarantine reduces transmission (if infected is quarantined, less contact)
    if infected_agent.is_quarantined and infected_agent.quarantine_compliance:
        prob *= 0.1  # 90% reduction in contacts

    return prob


def proxy(x, y, agent, other_agents, agents_dict):
    """Enhanced proximity check with detailed transmission calculation"""
    contagion_dist = DiseaseParams.CONTAGION_DIST

    for other_id, other_agent in agents_dict.items():
        if other_id == agent.id:
            continue

        # Only infected agents can transmit
        if other_agent.state != DiseaseParams.STATE_INFECTED:
            continue

        # Skip if quarantined with good compliance
        if other_agent.is_quarantined and other_agent.quarantine_compliance:
            continue

        # Calculate distance
        dx = x - other_agent.x
        dy = y - other_agent.y
        r = math.sqrt(dx*dx + dy*dy)

        if r < contagion_dist and r > 0.0:
            # Calculate transmission probability
            trans_prob = calculate_transmission_prob(
                other_agent,
                agent,
                DiseaseParams.BASE_TRANSMISSION_PROB
            )

            if random.random() < trans_prob:
                return True, other_agent.id

    return False, None

class Game:
    def __init__(self, gameWidth, gameHeight):
        self.root = Tk()
        self.gameWidth = gameWidth
        self.gameHeight = gameHeight
        self.gameWindow()

        self.x0 = self.gameWidth/2
        self.y0 = self.gameHeight/2

        # Initialize agents dictionary
        self.agents = {}

        # Population parameters
        population = 100
        initial_infection_rate = 0.05  # Start with 5% infected

        # Age distribution (approximate US demographics)
        age_distribution = [0.25, 0.60, 0.15]  # Young, Adult, Elderly

        # Hospital tracking
        self.hospital_capacity = int(population * DiseaseParams.HOSPITAL_BEDS_PER_100 / 100.0)
        self.icu_capacity = int(population * DiseaseParams.ICU_BEDS_PER_100 / 100.0)
        self.hospitalized_count = 0
        self.icu_count = 0

        # Statistics tracking
        self.total_deaths = 0
        self.total_infected = 0
        self.total_recovered = 0

        # Create agents
        r = 2.0
        for n in range(0, population):
            tag = "mover" + str(n)
            cmx, cmy = random.random()*500+250, random.random()*500+250
            vx, vy = (random.random()-0.5), (random.random()-0.5)

            # Assign age group based on distribution
            rand_age = random.random()
            if rand_age < age_distribution[0]:
                age_group = DiseaseParams.AGE_YOUNG
                color = "white"
            elif rand_age < age_distribution[0] + age_distribution[1]:
                age_group = DiseaseParams.AGE_ADULT
                color = "white"
            else:
                age_group = DiseaseParams.AGE_ELDERLY
                color = "white"

            # Create visual representation
            cm = draw_circle(int(r), cmx, cmy)
            obj = self.canvas.create_polygon(cm, outline=color, width=3, tags=tag)

            # Create agent
            agent = Agent(tag, cmx, cmy, vx, vy, age_group, obj)

            # Initial infections
            if random.random() < initial_infection_rate:
                self.infect_agent(agent, initial=True)

            self.agents[tag] = agent

        # Draw boundaries
        leftbarrier = 250
        rightbarrier = 750
        topbarrier = 250
        bottombarrier = 750
        self.leftbarrier = leftbarrier
        self.rightbarrier = rightbarrier
        self.topbarrier = topbarrier
        self.bottombarrier = bottombarrier

        self.canvas.create_polygon(draw_circle(int(r),rightbarrier,bottombarrier), outline="green", width=3, tags="box1")
        self.canvas.create_polygon(draw_circle(int(r),leftbarrier,bottombarrier), outline="green", width=3, tags="box2")
        self.canvas.create_polygon(draw_circle(int(r),rightbarrier,topbarrier), outline="green", width=3, tags="box3")
        self.canvas.create_polygon(draw_circle(int(r),leftbarrier,topbarrier), outline="green", width=3, tags="box4")

        # Store previous positions for movement
        self.prevx = {tag: agent.x for tag, agent in self.agents.items()}
        self.prevy = {tag: agent.y for tag, agent in self.agents.items()}

        # Simulation parameters
        steps_per_day = 100
        simulation_days = 50
        total_steps = simulation_days * steps_per_day

        # Main simulation loop
        for step in range(0, total_steps):
            self.update_step(step, steps_per_day)
            time.sleep(0.01)
            self.canvas.update()

            # Print statistics every simulated day
            if step % steps_per_day == 0:
                self.print_statistics(step / steps_per_day)

        self.root.destroy()

    def infect_agent(self, agent, initial=False):
        """Infect an agent and set disease parameters"""
        if initial:
            # Initial infections start in infected state
            agent.state = DiseaseParams.STATE_INFECTED
            agent.infection_timer = 1.0
        else:
            # New exposures start in exposed state (incubation)
            agent.state = DiseaseParams.STATE_EXPOSED
            agent.exposure_timer = max(0.1, random.gauss(
                DiseaseParams.INCUBATION_MEAN,
                DiseaseParams.INCUBATION_STD
            ))

        # Set infectious period
        agent.infectious_period = max(1.0, random.gauss(
            DiseaseParams.INFECTIOUS_MEAN,
            DiseaseParams.INFECTIOUS_STD
        ))

        # Determine if asymptomatic
        if random.random() < DiseaseParams.ASYMPTOMATIC_PROB[agent.age_group]:
            agent.is_asymptomatic = True
            agent.severity = DiseaseParams.SEVERITY_ASYMPTOMATIC
        else:
            # Determine severity based on age
            severity_probs = DiseaseParams.SEVERITY_DISTRIBUTION[agent.age_group]
            rand = random.random()
            cumulative = 0.0
            for sev_level, prob in enumerate(severity_probs):
                cumulative += prob
                if rand < cumulative:
                    agent.severity = sev_level
                    break

        self.total_infected += 1

    def update_step(self, step, steps_per_day):
        """Update all agents for one simulation step"""

        # Update each agent
        for tag, agent in self.agents.items():
            # Skip dead agents
            if agent.state == DiseaseParams.STATE_DEAD:
                continue

            # Update disease state
            self.update_disease_state(agent, steps_per_day)

            # Check for new exposures (only susceptible agents)
            if agent.state == DiseaseParams.STATE_SUSCEPTIBLE:
                exposed, source_id = proxy(agent.x, agent.y, agent, self.agents, self.agents)
                if exposed:
                    self.infect_agent(agent)
                    # Contact tracing
                    if random.random() < DiseaseParams.CONTACT_TRACING_PROB:
                        agent.traced_contacts.append(source_id)

            # Testing and quarantine
            if not agent.is_quarantined and random.random() < DiseaseParams.DAILY_TEST_PROB / steps_per_day:
                if agent.state == DiseaseParams.STATE_INFECTED or agent.state == DiseaseParams.STATE_EXPOSED:
                    agent.is_quarantined = True
                    self.update_agent_color(agent)

            # Movement (if not quarantined or not compliant)
            if not agent.is_quarantined or not agent.quarantine_compliance:
                if agent.state != DiseaseParams.STATE_DEAD and not agent.is_hospitalized:
                    self.move_agent(agent)

    def update_disease_state(self, agent, steps_per_day):
        """Update disease progression for an agent"""

        if agent.state == DiseaseParams.STATE_EXPOSED:
            # Incubation period
            agent.exposure_timer -= 1.0 / steps_per_day
            if agent.exposure_timer <= 0:
                # Progress to infected
                agent.state = DiseaseParams.STATE_INFECTED
                agent.infection_timer = agent.infectious_period
                self.update_agent_color(agent)

        elif agent.state == DiseaseParams.STATE_INFECTED:
            # Infectious period
            agent.infection_timer -= 1.0 / steps_per_day
            agent.days_since_infection += 1.0 / steps_per_day

            # Check for hospitalization (severe and critical cases)
            if not agent.is_hospitalized:
                if agent.severity == DiseaseParams.SEVERITY_SEVERE:
                    if self.hospitalized_count < self.hospital_capacity:
                        agent.is_hospitalized = True
                        self.hospitalized_count += 1
                elif agent.severity == DiseaseParams.SEVERITY_CRITICAL:
                    if self.icu_count < self.icu_capacity:
                        agent.is_in_icu = True
                        agent.is_hospitalized = True
                        self.icu_count += 1
                        self.hospitalized_count += 1

            # Check for death
            mortality_rate = DiseaseParams.MORTALITY_RATE.get(
                (agent.age_group, agent.severity), 0.0
            )
            # Increase mortality if hospital/ICU is full
            if agent.severity == DiseaseParams.SEVERITY_SEVERE and not agent.is_hospitalized:
                mortality_rate *= 3.0  # Triple mortality without hospital care
            if agent.severity == DiseaseParams.SEVERITY_CRITICAL and not agent.is_in_icu:
                mortality_rate *= 5.0  # 5x mortality without ICU

            if random.random() < mortality_rate / steps_per_day:
                agent.state = DiseaseParams.STATE_DEAD
                self.total_deaths += 1
                if agent.is_hospitalized:
                    self.hospitalized_count -= 1
                if agent.is_in_icu:
                    self.icu_count -= 1
                self.canvas.itemconfig(agent.obj, outline="black")
                return

            # Recovery
            if agent.infection_timer <= 0:
                agent.state = DiseaseParams.STATE_RECOVERED
                agent.immunity_level = 1.0  # Full immunity upon recovery
                agent.is_quarantined = False
                self.total_recovered += 1
                if agent.is_hospitalized:
                    self.hospitalized_count -= 1
                if agent.is_in_icu:
                    self.icu_count -= 1
                agent.is_hospitalized = False
                agent.is_in_icu = False
                self.update_agent_color(agent)

        elif agent.state == DiseaseParams.STATE_RECOVERED:
            # Immunity waning
            decay_rate = math.log(2) / DiseaseParams.IMMUNITY_HALFLIFE
            agent.immunity_level *= math.exp(-decay_rate / steps_per_day)

            # If immunity drops below threshold, become susceptible again
            if agent.immunity_level < 0.1:
                agent.state = DiseaseParams.STATE_SUSCEPTIBLE
                agent.immunity_level = 0.0
                self.update_agent_color(agent)

    def move_agent(self, agent):
        """Move an agent with boundary checking"""
        sidebounce = False
        topbounce = False

        if abs(agent.x - self.rightbarrier) <= 1.0 or abs(agent.x - self.leftbarrier) <= 1.0:
            sidebounce = True
        if abs(agent.y - self.topbarrier) <= 1.0 or abs(agent.y - self.bottombarrier) <= 1.0:
            topbounce = True

        agent.x, agent.y, agent.vx, agent.vy = move_straight(
            agent.x, agent.y, agent.vx, agent.vy, sidebounce, topbounce
        )

        # Update canvas position
        dx = agent.x - self.prevx[agent.id]
        dy = agent.y - self.prevy[agent.id]
        self.canvas.move(agent.id, dx, dy)
        self.prevx[agent.id] = agent.x
        self.prevy[agent.id] = agent.y

    def update_agent_color(self, agent):
        """Update agent visualization based on disease state"""
        if agent.state == DiseaseParams.STATE_SUSCEPTIBLE:
            color = "white"
        elif agent.state == DiseaseParams.STATE_EXPOSED:
            color = "yellow"  # Exposed but not yet infectious
        elif agent.state == DiseaseParams.STATE_INFECTED:
            if agent.is_quarantined:
                color = "violet"
            elif agent.is_hospitalized:
                color = "orange"
            elif agent.is_asymptomatic:
                color = "pink"  # Asymptomatic infected
            else:
                color = "red"  # Symptomatic infected
        elif agent.state == DiseaseParams.STATE_RECOVERED:
            color = "blue"
        elif agent.state == DiseaseParams.STATE_DEAD:
            color = "black"
        else:
            color = "white"

        self.canvas.itemconfig(agent.obj, outline=color)

    def print_statistics(self, day):
        """Print current epidemic statistics"""
        susceptible = sum(1 for a in self.agents.values() if a.state == DiseaseParams.STATE_SUSCEPTIBLE)
        exposed = sum(1 for a in self.agents.values() if a.state == DiseaseParams.STATE_EXPOSED)
        infected = sum(1 for a in self.agents.values() if a.state == DiseaseParams.STATE_INFECTED)
        recovered = sum(1 for a in self.agents.values() if a.state == DiseaseParams.STATE_RECOVERED)

        print("Day %d: S=%d E=%d I=%d R=%d D=%d | Hosp=%d/%d ICU=%d/%d | Total Infected=%d" % (
            day, susceptible, exposed, infected, recovered, self.total_deaths,
            self.hospitalized_count, self.hospital_capacity,
            self.icu_count, self.icu_capacity,
            self.total_infected
        ))


    def gameWindow(self):
        self.frame = Frame(self.root)
        self.frame.pack(fill=BOTH, expand=YES)

        self.canvas = Canvas(self.frame,width=self.gameWidth, height=self.gameHeight, bg="black", takefocus=1)
        self.canvas.pack(fill=BOTH, expand=YES)

asteroids = Game(1000,1000) #300,300)