#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
core/particle_lattice.py
========================
Module 2: Ibn Hishām's Closed Particle Lattice (Mughnī al-Labīb) for Rootformeranalyzer v2.0.
Handles closed-class particles with no root, distinguishes particles from root-bearing
homographs, and enforces honest DEFER on genuine unvocalized collisions (e.g. من).

Turn 232 & 233 Mandates:
1. Forms that match closed particles return zero-root (non-root particle).
2. Root-bearing nominals (فلاح, كلام, خلاف) take precedence via the root lexicon.
3. Genuine homographs emit DEFER with candidate explanations.
"""

from typing import Dict, List, Optional, Set, Tuple

# Pure particles that NEVER bear a root in Classical Arabic
PURE_PARTICLES: Dict[str, str] = {
    # Prepositions
    'في': 'preposition',
    'إلى': 'preposition',
    'الي': 'preposition',
    'على': 'preposition',
    'علي': 'preposition',
    'عن': 'preposition',
    'حتى': 'particle_preposition',
    'مذ': 'preposition',
    'منذ': 'preposition',
    # Inna and its sisters
    'إن': 'accusative_particle',
    'إنّ': 'accusative_particle',
    'أن': 'subordinating_particle',
    'أنّ': 'subordinating_particle',
    'كأن': 'particle',
    'كأنّ': 'particle',
    'لكن': 'particle',
    'لكنّ': 'particle',
    'ليت': 'particle',
    'لعل': 'particle',
    # Negation, condition, exception
    'لم': 'negative_jussive_particle',
    'لن': 'negative_subjunctive_particle',
    'لا': 'negative_particle',
    'لو': 'conditional_particle',
    'لولا': 'conditional_particle',
    'لوما': 'conditional_particle',
    'إلا': 'exception_particle',
    'إلاّ': 'exception_particle',
    'هل': 'interrogative_particle',
    'بل': 'adversative_particle',
    'ثم': 'conjunction',
    'كي': 'subjunctive_particle',
    'لكيلا': 'compound_particle',
    'حيث': 'spatial_adverb',
    'إذا': 'temporal_conditional_particle',
    'إذ': 'temporal_particle',
    'أما': 'expository_particle',
    'إما': 'alternative_particle',
    'بلى': 'affirmation_particle',
    'نعم': 'affirmation_particle',
}

# Genuine homographs between closed particles and root-bearing verbs/nouns (DSH Turn 232)
GENUINE_HOMOGRAPHS: Dict[str, List[Tuple[str, str, str]]] = {
    'من': [
        ('من', 'preposition / relative pronoun', 'particle'),
        ('منن', 'verb مَنَّ (to bestow favour)', 'verb')
    ],
    'ما': [
        ('ما', 'relative / negative / conditional particle', 'particle'),
        ('موه', 'noun ماء / ما (water)', 'noun')
    ],
    'كل': [
        ('كلل', 'noun كُلّ (every/all) / verb كَلَّ', 'noun'),
        ('أكل', 'imperative verb كُلْ (eat)', 'verb')
    ],
    'قل': [
        ('قول', 'imperative verb قُلْ (say)', 'verb'),
        ('قلل', 'verb قَلَّ (to be few)', 'verb')
    ],
    'عن': [
        ('عن', 'preposition عَنْ', 'particle'),
        ('عنن', 'verb عَنَّ (to appear)', 'verb')
    ]
}

class ParticleLattice:
    """
    Ibn Hishām's Closed Particle Lattice.
    """
    def __init__(self):
        self.pure_particles = PURE_PARTICLES
        self.homographs = GENUINE_HOMOGRAPHS

    def is_particle(self, text: str) -> bool:
        t = text.strip()
        return t in self.pure_particles

    def check_particle(self, text: str) -> Optional[Dict]:
        t = text.strip()
        if t in self.pure_particles:
            return {
                'surface': t,
                'is_particle': True,
                'root': None,
                'wazn': None,
                'category': self.pure_particles[t],
                'status': 'EXACT_PARTICLE',
                'defer': False
            }
        if t in self.homographs:
            candidates = self.homographs[t]
            return {
                'surface': t,
                'is_particle': True,
                'root': None,  # Abstain from confident wrong pick
                'wazn': None,
                'category': 'homograph_collision',
                'status': 'DEFER_HOMOGRAPH',
                'defer': True,
                'candidates': candidates
            }
        return None
