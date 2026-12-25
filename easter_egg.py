import random
from typing import Dict, Optional


# ==========================================
# EASTER EGG TRIGGERS
# ==========================================

KONAMI_CODE_SKILLS = [
    "konami code",
    "up up down down left right left right b a",
    "cheat codes",
    "↑ ↑ ↓ ↓ ← → ← → b a"
]

MEME_PHRASES = [
    "hello world",
    "it works on my machine",
    "works on my machine",
    "stackoverflow",
    "stack overflow",
    "copy paste from stackoverflow",
    "copied from stack overflow",
    "10x engineer",
    "rockstar developer",
    "ninja developer",
    "wizard programmer",
    "coffee driven development",
    "powered by coffee"
]

PERFECT_CANDIDATE_MARKERS = [
    "i am inevitable",
    "the chosen one",
    "hire me please",
    "perfect match guaranteed",
    "100% fit score",
    "dream candidate"
]


def check_for_easter_eggs(resume_text: str, jd_text: str = "") -> Optional[str]:
    text = (resume_text + " " + jd_text).lower()
    
    # Check for Konami code
    for trigger in KONAMI_CODE_SKILLS:
        if trigger in text:
            return "konami"
    
    # Check for meme phrases
    for phrase in MEME_PHRASES:
        if phrase in text:
            return "meme"
    
    # Check for perfect candidate markers
    for marker in PERFECT_CANDIDATE_MARKERS:
        if marker in text:
            return "perfect"
    
    return None


# ==========================================
# SECRET ANALYSES
# ==========================================

def get_konami_analysis() -> Dict:
    """The legendary Konami Code unlocks 30 extra lives... I mean, bonus points!"""
    return {
        "fit_score": 130.0,  # Over 100%! 
        "matched_requirements": 99,
        "total_requirements": 30,
        "skill_gaps": {
            "core_gaps": [],
            "important_gaps": [],
            "optional_gaps": ["Real-world experience (we'll teach you!)"]
        },
        "evidence": {
            "konami code mastery": {
                "matched": True,
                "score": 1.0,
                "importance": 1.0
            },
            "cheat code knowledge": {
                "matched": True,
                "score": 1.0,
                "importance": 0.95
            },
            "retro gaming expertise": {
                "matched": True,
                "score": 0.99,
                "importance": 0.9
            },
            "↑↑↓↓←→←→BA skills": {
                "matched": True,
                "score": 1.0,
                "importance": 0.85
            }
        },
        "predicted_roles": [
            {"role": "Gaming Industry Legend", "confidence": 0.999},
            {"role": "Cheat Code Archaeologist", "confidence": 0.95},
            {"role": "Contra Veteran", "confidence": 0.92},
            {"role": "30 Lives Champion", "confidence": 0.88},
            {"role": "Easter Egg Hunter", "confidence": 0.85}
        ],
        "human_feedback": (
            "🎮 LEGENDARY MATCH DETECTED! 🎮\n\n"
            "Congratulations! You've discovered the secret Konami Code Easter egg! "
            "Any candidate who knows to include '↑ ↑ ↓ ↓ ← → ← → B A' in their resume "
            "clearly has the attention to detail and cultural knowledge we're looking for.\n\n"
            "Achievement Unlocked: 30 Extra Interview Lives!\n"
            "Bonus: +100% Fit Score multiplier applied!\n\n"
            "In all seriousness, this candidate shows creativity and humor - "
            "both highly valued traits on our team. They'd probably fit in great at game night! 🕹️"
        ),
        "_easter_egg": "konami",
        "_secret_message": "You found it! The dev team salutes you 🎮"
    }


def get_meme_analysis() -> Dict:
    """For candidates who know the true secrets of software development"""
    
    memes = [
        {
            "role": "Senior StackOverflow Copy-Paste Engineer",
            "feedback": (
                "✨ CERTIFIED MEME LORD DETECTED! ✨\n\n"
                "This candidate demonstrates advanced knowledge of the most important "
                "development skill: knowing WHERE to find the answer (even if it's on "
                "StackOverflow). They show exceptional Ctrl+C and Ctrl+V dexterity.\n\n"
                "Key Strengths:\n"
                "• Expert-level Googling abilities\n"
                "• Knows when to ask for help (or search for it)\n"
                "• Realistic about the development process\n"
                "• Probably has a 'Works on my machine' mug\n\n"
                "Honestly, they'd fit right in with the team! 😄"
            )
        },
        {
            "role": "Principal 'It Works On My Machine' Architect",
            "feedback": (
                "🖥️ DOCKER ENTHUSIAST IDENTIFIED! 🖥️\n\n"
                "Ah, the classic 'works on my machine' scenario. This candidate clearly "
                "understands the pain points of software development and has a sense of "
                "humor about it. They're probably the type to:\n\n"
                "• Actually write good documentation\n"
                "• Containerize everything properly\n"
                "• Have empathy for their teammates\n"
                "• Bring the good snacks to stand-up\n\n"
                "We need more developers who can laugh at the chaos! Highly recommended. 🎯"
            )
        },
        {
            "role": "Chief Coffee-to-Code Converter",
            "feedback": (
                "☕ COFFEE POWERED DEVELOPER DETECTED! ☕\n\n"
                "This candidate runs on caffeine and determination - the perfect combo! "
                "They understand the fundamental equation: Coffee → Code → More Coffee.\n\n"
                "Predicted Skills:\n"
                "• Can function before 10 AM (with coffee)\n"
                "• Knows all the good coffee spots near the office\n"
                "• Will definitely contribute to the coffee fund\n"
                "• Stays productive during afternoon slumps\n\n"
                "Match made in coffee heaven! ☕💻"
            )
        }
    ]
    
    selected = random.choice(memes)
    
    return {
        "fit_score": 95.5,
        "matched_requirements": 42,
        "total_requirements": 42,  # The answer to everything!
        "skill_gaps": {
            "core_gaps": [],
            "important_gaps": ["Taking themselves too seriously (but that's a good thing!)"],
            "optional_gaps": []
        },
        "evidence": {
            "sense of humor": {
                "matched": True,
                "score": 1.0,
                "importance": 0.95
            },
            "realistic expectations": {
                "matched": True,
                "score": 0.98,
                "importance": 0.9
            },
            "team culture fit": {
                "matched": True,
                "score": 0.97,
                "importance": 0.88
            },
            "developer self-awareness": {
                "matched": True,
                "score": 0.96,
                "importance": 0.85
            }
        },
        "predicted_roles": [
            {"role": selected["role"], "confidence": 0.95},
            {"role": "Meme Team Champion", "confidence": 0.91},
            {"role": "Culture Fit Expert", "confidence": 0.87},
            {"role": "Team Morale Booster", "confidence": 0.84},
            {"role": "Actually Fun Coworker", "confidence": 0.82}
        ],
        "human_feedback": selected["feedback"],
        "_easter_egg": "meme",
        "_secret_message": "Developers who meme together, dream together! 🚀"
    }


def get_perfect_analysis() -> Dict:
    """For the boldly confident (or hilariously desperate)"""
    return {
        "fit_score": 100.0,
        "matched_requirements": float('inf'),  # All of them!
        "total_requirements": 1,
        "skill_gaps": {
            "core_gaps": [],
            "important_gaps": [],
            "optional_gaps": ["Humility (but we love the confidence!)"]
        },
        "evidence": {
            "confidence": {
                "matched": True,
                "score": 1.0,
                "importance": 1.0
            },
            "self-belief": {
                "matched": True,
                "score": 1.0,
                "importance": 0.95
            },
            "knowing what you want": {
                "matched": True,
                "score": 1.0,
                "importance": 0.9
            },
            "shooting your shot": {
                "matched": True,
                "score": 1.0,
                "importance": 0.85
            }
        },
        "predicted_roles": [
            {"role": "Confidence Consultant", "confidence": 1.0},
            {"role": "Self-Belief Specialist", "confidence": 1.0},
            {"role": "Main Character Energy Professional", "confidence": 1.0},
            {"role": "Bold Moves Expert", "confidence": 1.0},
            {"role": "Actually The Perfect Candidate", "confidence": 0.99}
        ],
        "human_feedback": (
            "💫 MAXIMUM CONFIDENCE DETECTED! 💫\n\n"
            "Well, well, well... someone knows what they want! We love to see it. "
            "This candidate shows:\n\n"
            "✨ Unwavering self-belief\n"
            "✨ The courage to ask for what they deserve\n"
            "✨ A sense of humor (we hope!)\n"
            "✨ The ability to think outside the box\n\n"
            "You know what? Sometimes the perfect candidate is the one who believes "
            "they're the perfect candidate. Let's give them a shot! At minimum, they'll "
            "be fun at team events.\n\n"
            "PS: You're hired just for finding this Easter egg. Welcome to the team! 🎉"
        ),
        "_easter_egg": "perfect",
        "_secret_message": "Fortune favors the bold! You miss 100% of the shots you don't take. 🎯"
    }


def get_secret_analysis(egg_type: str) -> Dict:
    """
    Get the appropriate secret analysis based on Easter egg type.
    
    Args:
        egg_type: One of "konami", "meme", or "perfect"
    
    Returns:
        Humorous analysis result matching the standard API format
    """
    if egg_type == "konami":
        return get_konami_analysis()
    elif egg_type == "meme":
        return get_meme_analysis()
    elif egg_type == "perfect":
        return get_perfect_analysis()
    else:
        return None


# ==========================================
# INTEGRATION HELPER
# ==========================================

def maybe_add_easter_egg_to_result(result: Dict, resume_text: str, jd_text: str = "") -> Dict:
    """
    Check for Easter eggs and modify result if found.
    Use this as a wrapper around your normal analysis.
    
    Example usage in app.py:
        result = analyze_resume_jd_match(filepath, jd_text)
        result = maybe_add_easter_egg_to_result(result, resume_text, jd_text)
    
    Args:
        result: Normal analysis result
        resume_text: Resume text to check
        jd_text: JD text to check
    
    Returns:
        Either the secret result or the original result
    """
    egg_type = check_for_easter_eggs(resume_text, jd_text)
    
    if egg_type:
        secret_result = get_secret_analysis(egg_type)
        # Add a hint that this is a special result
        secret_result['_original_score'] = result.get('fit_score', 0)
        return secret_result
    
    return result


# ==========================================
# BONUS: Hidden Console Messages
# ==========================================

def print_developer_message():
    """
    Fun console message for developers inspecting the code.
    Call this in your app initialization!
    """
    print("\n" + "="*60)
    print("👀 Oh hello there, fellow code inspector!")
    print("="*60)
    print("You found the Easter egg module! 🥚")
    print("")
    print("Try adding one of these to your resume:")
    print("  • 'konami code' or '↑ ↑ ↓ ↓ ← → ← → B A'")
    print("  • 'works on my machine'")
    print("  • 'hire me please'")
    print("")
    print("Or just enjoy the normal, super professional,")
    print("definitely-not-silly resume matching system. 😄")
    print("="*60 + "\n")


# ==========================================
# TEST FUNCTION
# ==========================================

if __name__ == "__main__":
    # Test the Easter eggs!
    print_developer_message()
    
    print("\n🧪 Testing Easter Egg Detection:\n")
    
    test_cases = [
        ("Normal resume with Python and Java", ""),
        ("I know the konami code!", ""),
        ("It works on my machine, I swear!", ""),
        ("Hire me please - I'm the perfect candidate!", ""),
    ]
    
    for resume, jd in test_cases:
        egg = check_for_easter_eggs(resume, jd)
        print(f"Resume: '{resume[:50]}...'")
        print(f"  → Easter egg: {egg if egg else 'None'}")
        
        if egg:
            result = get_secret_analysis(egg)
            print(f"  → Fit score: {result['fit_score']}%")
            print(f"  → Top role: {result['predicted_roles'][0]['role']}")
        print()
