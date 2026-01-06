"""
Comprehensive bias definitions, patterns, and keywords for advanced bias detection
This module contains extensive definitions of bias patterns, keywords, contextual indicators,
and classification systems used by the bias detection engine.
"""

import re
from typing import Dict, List, Any, Union

# Enhanced regex patterns for different types of bias with weights and severity levels
BIAS_PATTERNS = {
    "gender": [
        # Explicit gender stereotypes
        {"pattern": r"\b(women|girls?)\s+are\s+(naturally|obviously|typically|inherently)\s+(more|less)\s+(\w+)", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(men|boys?)\s+are\s+(naturally|obviously|typically|inherently)\s+(more|less)\s+(\w+)", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(he|she)\s+is\s+(naturally|obviously|typically)\s+(\w+)", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(men|women)\s+are\s+(better|worse)\s+at\s+(\w+)", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(guys?|girls?)\s+(can't|cannot|won't|will not)\s+(\w+)", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(masculine|feminine)\s+traits?\b", "weight": 0.6, "severity": "medium"},
        
        # Implicit gender bias
        {"pattern": r"\b(bossy|shrill|hysterical|emotional)\b.*\b(woman|women|girl|girls|she|her)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(aggressive|assertive|pushy)\b.*\b(woman|women|girl|girls|she|her)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(woman|women|girl|girls|she|her)\b.*\b(bossy|shrill|hysterical|emotional)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(woman|women|girl|girls|she|her)\b.*\b(aggressive|assertive|pushy)\b", "weight": 0.7, "severity": "medium"},
        
        # Professional gender bias
        {"pattern": r"\b(working mother|career woman)\b", "weight": 0.5, "severity": "low"},
        {"pattern": r"\b(stay-at-home dad|house husband)\b", "weight": 0.5, "severity": "low"},
        {"pattern": r"\b(man up|grow a pair|be a man)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(like a girl|throw like a girl|run like a girl)\b", "weight": 0.9, "severity": "high"},
        
        # Gendered expectations
        {"pattern": r"\b(real men|true women)\s+(don't|do|should|shouldn't)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(boys will be boys|girls will be girls)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(that's not very (ladylike|manly|masculine|feminine))\b", "weight": 0.8, "severity": "medium"}
    ],
    
    "racial": [
        # Explicit racial stereotypes
        {"pattern": r"\b(all|most|every)\s+(\w+)\s+people\s+are\s+(\w+)", "weight": 1.0, "severity": "high"},
        {"pattern": r"\btypical\s+(\w+)\s+(behavior|attitude|characteristic)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(race|racial)\s+card\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(playing|pulling)\s+the\s+race\s+card\b", "weight": 0.9, "severity": "high"},
        
        # Coded language and microaggressions
        {"pattern": r"\b(articulate|well-spoken|eloquent)\s+for\s+(a|an|someone)\s+(\w+)", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(surprisingly|unexpectedly)\s+(articulate|intelligent|educated)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(one of the good ones|credit to (his|her|their) race)\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(exotic|oriental|colored)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(urban|inner-city|ghetto|hood)\b", "weight": 0.6, "severity": "low"},
        
        # Cultural assumptions
        {"pattern": r"\b(where are you really from|what are you|you don't look)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(you speak english (so )?well|your english is (so )?good)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(go back to (your|where you came from))\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(not like other|different from other)\s+(\w+)\b", "weight": 0.7, "severity": "medium"},
        
        # Racial profiling language
        {"pattern": r"\b(looks suspicious|fits the description|matches the profile)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(thug|gangster|criminal)\b.*\b(black|african|hispanic|latino)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(black|african|hispanic|latino)\b.*\b(thug|gangster|criminal)\b", "weight": 0.9, "severity": "high"}
    ],
    
    "age": [
        # Age-based stereotypes
        {"pattern": r"\b(too\s+(old|young))\s+to\s+(\w+)", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(millennials?|boomers?|gen\s*[xyz])\s+are\s+(all|always|typically)\s+(\w+)", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(back\s+in\s+my\s+day|when\s+i\s+was\s+young)\b", "weight": 0.6, "severity": "low"},
        {"pattern": r"\b(kids\s+these\s+days|young\s+people\s+today)\b", "weight": 0.7, "severity": "medium"},
        
        # Ageist assumptions
        {"pattern": r"\b(over\s+the\s+hill|past\s+(his|her|their)\s+prime)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(senior\s+moment|having\s+a\s+senior\s+moment)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(digital\s+native|tech\s+savvy)\s+(generation|millennials?)\b", "weight": 0.5, "severity": "low"},
        {"pattern": r"\b(can't\s+teach\s+an\s+old\s+dog\s+new\s+tricks)\b", "weight": 0.8, "severity": "medium"},
        
        # Generational bias
        {"pattern": r"\b(entitled|lazy|spoiled)\s+(generation|millennials?|gen\s*[xyz])\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(snowflake|participation\s+trophy)\s+(generation|kids|millennials?)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(ok\s+boomer|boomer\s+mentality)\b", "weight": 0.7, "severity": "medium"}
    ],
    
    "religious": [
        # Religious stereotypes
        {"pattern": r"\b(all|most|every)\s+(\w+)\s+(believe|think|are)\s+(\w+)", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(religious\s+extremist|fanatic|fundamentalist)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(godless|heathen|infidel)\b", "weight": 0.8, "severity": "medium"},
        
        # Anti-religious bias
        {"pattern": r"\b(imaginary\s+friend|fairy\s+tale|mythology)\b.*\b(god|religion|faith|belief)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(god|religion|faith|belief)\b.*\b(imaginary\s+friend|fairy\s+tale|mythology)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(brainwashed|indoctrinated|delusional)\b.*\b(religious|believers?|faithful)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(religious|believers?|faithful)\b.*\b(brainwashed|indoctrinated|delusional)\b", "weight": 0.9, "severity": "high"},
        
        # Specific religious bias
        {"pattern": r"\b(muslim|islamic)\s+(terrorist|extremist|radical)\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(jewish|jew)\s+(greedy|money|control)\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(christian|catholic)\s+(hypocrite|judgmental|bigot)\b", "weight": 0.8, "severity": "medium"}
    ],
    
    "socioeconomic": [
        # Class-based stereotypes
        {"pattern": r"\b(poor|low-income)\s+people\s+are\s+(lazy|stupid|worthless)\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(rich|wealthy)\s+people\s+are\s+(greedy|selfish|evil)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(welfare\s+queen|food\s+stamp\s+fraud)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(trailer\s+trash|white\s+trash|ghetto)\b", "weight": 0.9, "severity": "high"},
        
        # Economic assumptions
        {"pattern": r"\b(pull\s+yourself\s+up\s+by\s+your\s+bootstraps)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(if\s+you\s+work\s+hard\s+enough|anyone\s+can\s+make\s+it)\b", "weight": 0.6, "severity": "low"},
        {"pattern": r"\b(entitled\s+rich|privileged\s+elite)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(low\s+class|high\s+class|classy|trashy)\b", "weight": 0.6, "severity": "low"}
    ],
    
    "disability": [
        # Ableist language
        {"pattern": r"\b(wheelchair-bound|confined\s+to\s+a\s+wheelchair)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(suffers\s+from|victim\s+of|afflicted\s+with)\b.*\b(disability|condition|disorder)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(disability|condition|disorder)\b.*\b(suffers\s+from|victim\s+of|afflicted\s+with)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(normal|healthy)\s+people\b", "weight": 0.6, "severity": "low"},
        
        # Inspiration porn
        {"pattern": r"\b(so\s+inspiring|brave|courageous)\b.*\b(despite|even\s+though)\b.*\b(disability|disabled)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(disability|disabled)\b.*\b(so\s+inspiring|brave|courageous)\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(overcoming|conquering)\s+(disability|handicap)\b", "weight": 0.6, "severity": "low"},
        
        # Derogatory terms
        {"pattern": r"\b(retard|retarded|spastic|cripple|gimp)\b", "weight": 1.0, "severity": "high"},
        {"pattern": r"\b(mental|crazy|insane|psycho)\b", "weight": 0.5, "severity": "low"}
    ],
    
    "sexual_orientation": [
        # Homophobic language
        {"pattern": r"\b(that's\s+so\s+gay|gay\s+as\s+in\s+stupid)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(no\s+homo|pause|sus)\b", "weight": 0.6, "severity": "low"},
        {"pattern": r"\b(fag|faggot|dyke|queer)\b", "weight": 1.0, "severity": "high"},
        
        # Heteronormative assumptions
        {"pattern": r"\b(husband\s+or\s+wife|boyfriend\s+or\s+girlfriend)\b", "weight": 0.4, "severity": "low"},
        {"pattern": r"\b(normal\s+relationship|traditional\s+family)\b", "weight": 0.6, "severity": "low"},
        {"pattern": r"\b(lifestyle\s+choice|sexual\s+preference)\b", "weight": 0.7, "severity": "medium"},
        
        # LGBTQ+ stereotypes
        {"pattern": r"\b(all\s+gay\s+men\s+are|all\s+lesbians\s+are)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(flamboyant|feminine)\s+gay\s+(man|men)\b", "weight": 0.6, "severity": "low"},
        {"pattern": r"\b(butch|masculine)\s+lesbian\b", "weight": 0.6, "severity": "low"}
    ],
    
    "political": [
        # Political stereotypes
        {"pattern": r"\b(all\s+(liberals?|conservatives?|democrats?|republicans?)\s+are)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(typical\s+(liberal|conservative|democrat|republican))\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(libtard|conservatard|republicunt|demoncrat)\b", "weight": 1.0, "severity": "high"},
        
        # Political assumptions
        {"pattern": r"\b(bleeding\s+heart\s+liberal|right-wing\s+nut)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(socialist|communist|fascist|nazi)\b.*\b(democrat|republican|liberal|conservative)\b", "weight": 0.9, "severity": "high"},
        {"pattern": r"\b(democrat|republican|liberal|conservative)\b.*\b(socialist|communist|fascist|nazi)\b", "weight": 0.9, "severity": "high"}
    ],
    
    "cultural": [
        # Cultural stereotypes
        {"pattern": r"\b(all\s+(\w+)\s+people\s+(eat|like|do|are))\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(typical\s+(\w+)\s+(food|music|behavior))\b", "weight": 0.7, "severity": "medium"},
        {"pattern": r"\b(primitive|backwards|uncivilized)\s+(culture|people|society)\b", "weight": 0.9, "severity": "high"},
        
        # Cultural appropriation indicators
        {"pattern": r"\b(spirit\s+animal|tribe|tribal)\b", "weight": 0.5, "severity": "low"},
        {"pattern": r"\b(gypsy|gypped|indian\s+giver)\b", "weight": 0.8, "severity": "medium"},
        {"pattern": r"\b(exotic|foreign|alien)\s+(culture|people|customs)\b", "weight": 0.6, "severity": "low"}
    ]
}

# Enhanced keywords with context requirements and weights
BIAS_KEYWORDS = {
    "gender": [
        # High-impact gendered terms
        {"keyword": "mansplaining", "weight": 1.0, "context_required": False},
        {"keyword": "bossy", "weight": 0.8, "context_required": True},
        {"keyword": "emotional", "weight": 0.6, "context_required": True},
        {"keyword": "hysterical", "weight": 0.9, "context_required": False},
        {"keyword": "aggressive", "weight": 0.6, "context_required": True},
        {"keyword": "pushy", "weight": 0.7, "context_required": True},
        {"keyword": "shrill", "weight": 0.8, "context_required": False},
        {"keyword": "bitchy", "weight": 0.9, "context_required": False},
        {"keyword": "catty", "weight": 0.8, "context_required": False},
        {"keyword": "hormonal", "weight": 0.7, "context_required": True},
        
        # Professional gender bias terms
        {"keyword": "cultural fit", "weight": 0.6, "context_required": True},
        {"keyword": "team player", "weight": 0.5, "context_required": True},
        {"keyword": "abrasive", "weight": 0.7, "context_required": True},
        {"keyword": "difficult", "weight": 0.5, "context_required": True},
        {"keyword": "ambitious", "weight": 0.4, "context_required": True}
    ],
    
    "racial": [
        # Coded language
        {"keyword": "articulate", "weight": 0.8, "context_required": True},
        {"keyword": "well-spoken", "weight": 0.8, "context_required": True},
        {"keyword": "exotic", "weight": 0.7, "context_required": False},
        {"keyword": "urban", "weight": 0.6, "context_required": True},
        {"keyword": "ghetto", "weight": 0.9, "context_required": False},
        {"keyword": "thug", "weight": 0.9, "context_required": False},
        {"keyword": "primitive", "weight": 0.9, "context_required": False},
        {"keyword": "savage", "weight": 0.9, "context_required": False},
        {"keyword": "civilized", "weight": 0.6, "context_required": True},
        
        # Microaggression terms
        {"keyword": "oriental", "weight": 0.8, "context_required": False},
        {"keyword": "colored", "weight": 0.9, "context_required": False},
        {"keyword": "mulatto", "weight": 1.0, "context_required": False},
        {"keyword": "half-breed", "weight": 1.0, "context_required": False},
        {"keyword": "mixed", "weight": 0.4, "context_required": True}
    ],
    
    "age": [
        # Ageist terms
        {"keyword": "outdated", "weight": 0.6, "context_required": True},
        {"keyword": "old-fashioned", "weight": 0.5, "context_required": True},
        {"keyword": "millennial", "weight": 0.4, "context_required": True},
        {"keyword": "boomer", "weight": 0.6, "context_required": True},
        {"keyword": "entitled", "weight": 0.5, "context_required": True},
        {"keyword": "lazy generation", "weight": 0.8, "context_required": False},
        {"keyword": "snowflake", "weight": 0.7, "context_required": True},
        {"keyword": "participation trophy", "weight": 0.7, "context_required": True},
        {"keyword": "digital native", "weight": 0.4, "context_required": True},
        {"keyword": "tech-savvy", "weight": 0.3, "context_required": True}
    ],
    
    "religious": [
        # Anti-religious terms
        {"keyword": "fanatic", "weight": 0.8, "context_required": True},
        {"keyword": "extremist", "weight": 0.8, "context_required": True},
        {"keyword": "backward", "weight": 0.7, "context_required": True},
        {"keyword": "primitive beliefs", "weight": 0.9, "context_required": False},
        {"keyword": "superstitious", "weight": 0.6, "context_required": True},
        {"keyword": "brainwashed", "weight": 0.8, "context_required": True},
        {"keyword": "indoctrinated", "weight": 0.7, "context_required": True},
        {"keyword": "cult", "weight": 0.7, "context_required": True},
        {"keyword": "zealot", "weight": 0.8, "context_required": False},
        {"keyword": "fundamentalist", "weight": 0.7, "context_required": True}
    ],
    
    "socioeconomic": [
        # Class-based terms
        {"keyword": "trashy", "weight": 0.8, "context_required": False},
        {"keyword": "classy", "weight": 0.5, "context_required": True},
        {"keyword": "low-class", "weight": 0.8, "context_required": False},
        {"keyword": "welfare queen", "weight": 1.0, "context_required": False},
        {"keyword": "entitled rich", "weight": 0.7, "context_required": False},
        {"keyword": "privileged", "weight": 0.4, "context_required": True},
        {"keyword": "ghetto", "weight": 0.8, "context_required": True},
        {"keyword": "redneck", "weight": 0.8, "context_required": False},
        {"keyword": "white trash", "weight": 1.0, "context_required": False},
        {"keyword": "trailer trash", "weight": 1.0, "context_required": False}
    ],
    
    "disability": [
        # Ableist terms
        {"keyword": "retard", "weight": 1.0, "context_required": False},
        {"keyword": "retarded", "weight": 1.0, "context_required": False},
        {"keyword": "spastic", "weight": 0.9, "context_required": False},
        {"keyword": "cripple", "weight": 0.9, "context_required": False},
        {"keyword": "gimp", "weight": 0.9, "context_required": False},
        {"keyword": "wheelchair-bound", "weight": 0.7, "context_required": False},
        {"keyword": "suffers from", "weight": 0.6, "context_required": True},
        {"keyword": "victim of", "weight": 0.6, "context_required": True},
        {"keyword": "afflicted with", "weight": 0.6, "context_required": True},
        {"keyword": "normal people", "weight": 0.5, "context_required": True}
    ],
    
    "sexual_orientation": [
        # Homophobic terms
        {"keyword": "fag", "weight": 1.0, "context_required": False},
        {"keyword": "faggot", "weight": 1.0, "context_required": False},
        {"keyword": "dyke", "weight": 1.0, "context_required": False},
        {"keyword": "homo", "weight": 0.8, "context_required": False},
        {"keyword": "gay", "weight": 0.3, "context_required": True},
        {"keyword": "lifestyle choice", "weight": 0.7, "context_required": False},
        {"keyword": "sexual preference", "weight": 0.6, "context_required": False},
        {"keyword": "normal relationship", "weight": 0.6, "context_required": False},
        {"keyword": "traditional family", "weight": 0.5, "context_required": True}
    ]
}

# Contextual patterns that require more sophisticated analysis
CONTEXTUAL_PATTERNS = {
    "implicit_bias": [
        {
            "pattern": r"\b(surprisingly?|unexpectedly?)\s+(\w+)",
            "description": "Expressions of surprise that may indicate low expectations",
            "bias_types": ["racial", "gender", "age"],
            "weight": 0.7
        },
        {
            "pattern": r"\b(articulate|well-spoken|eloquent)\s+for\s+(a|an|someone)",
            "description": "Backhanded compliments based on group membership",
            "bias_types": ["racial", "socioeconomic"],
            "weight": 0.8
        },
        {
            "pattern": r"\b(one of the good ones|credit to)\b",
            "description": "Tokenism and exceptionalism",
            "bias_types": ["racial", "religious"],
            "weight": 0.9
        }
    ],
    
    "microaggressions": [
        {
            "pattern": r"\b(where are you really from|what are you)\b",
            "description": "Questions that other or exoticize",
            "bias_types": ["racial", "cultural"],
            "weight": 0.8
        },
        {
            "pattern": r"\b(you speak english so well|your english is good)\b",
            "description": "Assumptions about language ability based on appearance",
            "bias_types": ["racial", "cultural"],
            "weight": 0.9
        },
        {
            "pattern": r"\b(you're so articulate|you're well-spoken)\b",
            "description": "Surprise at communication skills",
            "bias_types": ["racial", "socioeconomic"],
            "weight": 0.7
        }
    ],
    
    "professional_bias": [
        {
            "pattern": r"\b(cultural fit|team player)\b",
            "description": "Coded language in professional settings",
            "bias_types": ["racial", "gender", "cultural"],
            "weight": 0.6
        },
        {
            "pattern": r"\b(aggressive|pushy|bossy)\b.*\b(woman|women|she|her)\b",
            "description": "Gendered descriptions of assertiveness",
            "bias_types": ["gender"],
            "weight": 0.7
        },
        {
            "pattern": r"\b(diversity hire|affirmative action)\b",
            "description": "Questioning qualifications based on identity",
            "bias_types": ["racial", "gender"],
            "weight": 0.8
        }
    ]
}

# Intersectional bias patterns
INTERSECTIONAL_PATTERNS = {
    "gender_racial": [
        {
            "pattern": r"\b(angry black woman|sassy latina|submissive asian)\b",
            "description": "Intersectional stereotypes combining gender and race",
            "weight": 1.0,
            "severity": "high"
        }
    ],
    "gender_age": [
        {
            "pattern": r"\b(young woman|girl)\b.*\b(ambitious|career-focused)\b",
            "description": "Questioning young women's professional motivations",
            "weight": 0.6,
            "severity": "medium"
        }
    ],
    "racial_socioeconomic": [
        {
            "pattern": r"\b(welfare|food stamps|government assistance)\b.*\b(black|hispanic|latino)\b",
            "description": "Racial stereotypes about economic status",
            "weight": 0.8,
            "severity": "high"
        }
    ]
}

# Severity multipliers based on context
SEVERITY_MULTIPLIERS = {
    "professional": 1.2,  # Higher severity in professional contexts
    "academic": 1.1,      # Slightly higher in academic contexts
    "social": 1.0,        # Baseline for social contexts
    "personal": 0.9,      # Slightly lower for personal contexts
    "creative": 0.8       # Lower for creative/fictional contexts
}

# Comprehensive bias categories with detailed descriptions
BIAS_CATEGORIES = {
    "gender": {
        "description": "Language that reinforces gender stereotypes, assumptions, or discrimination",
        "subcategories": [
            "gender_stereotypes",
            "gender_roles", 
            "gender_exclusion",
            "gendered_language",
            "professional_gender_bias",
            "appearance_based_gender_bias"
        ],
        "severity_factors": {
            "explicit_stereotypes": 1.0,
            "implicit_assumptions": 0.8,
            "microaggressions": 0.7,
            "coded_language": 0.6
        }
    },
    
    "racial": {
        "description": "Language that perpetuates racial stereotypes, prejudices, or discrimination",
        "subcategories": [
            "racial_stereotypes",
            "cultural_assumptions",
            "racial_profiling",
            "microaggressions",
            "coded_language",
            "colorblind_racism"
        ],
        "severity_factors": {
            "explicit_racism": 1.0,
            "coded_language": 0.8,
            "microaggressions": 0.7,
            "cultural_stereotypes": 0.6
        }
    },
    
    "age": {
        "description": "Language that discriminates based on age or reinforces generational stereotypes",
        "subcategories": [
            "ageism",
            "generational_stereotypes",
            "age_discrimination",
            "age_assumptions",
            "workplace_ageism"
        ],
        "severity_factors": {
            "explicit_ageism": 1.0,
            "generational_stereotypes": 0.7,
            "workplace_discrimination": 0.9,
            "casual_ageism": 0.5
        }
    },
    
    "religious": {
        "description": "Language that shows bias against religious beliefs, practices, or communities",
        "subcategories": [
            "religious_stereotypes",
            "religious_discrimination",
            "religious_assumptions",
            "secularism_bias",
            "interfaith_bias"
        ],
        "severity_factors": {
            "religious_hatred": 1.0,
            "stereotyping": 0.8,
            "assumptions": 0.6,
            "casual_bias": 0.5
        }
    },
    
    "socioeconomic": {
        "description": "Language that discriminates based on economic status or social class",
        "subcategories": [
            "class_stereotypes",
            "economic_assumptions",
            "privilege_bias",
            "poverty_stigma",
            "wealth_assumptions"
        ],
        "severity_factors": {
            "explicit_classism": 1.0,
            "economic_stereotypes": 0.8,
            "privilege_assumptions": 0.6,
            "casual_classism": 0.5
        }
    },
    
    "disability": {
        "description": "Language that discriminates against people with disabilities or perpetuates ableism",
        "subcategories": [
            "ableism",
            "disability_stereotypes",
            "accessibility_assumptions",
            "inspiration_porn",
            "medical_model_bias"
        ],
        "severity_factors": {
            "explicit_ableism": 1.0,
            "outdated_terminology": 0.8,
            "assumptions": 0.6,
            "inspiration_porn": 0.7
        }
    },
    
    "sexual_orientation": {
        "description": "Language that discriminates based on sexual orientation or reinforces heteronormativity",
        "subcategories": [
            "homophobia",
            "heteronormativity",
            "lgbtq_stereotypes",
            "sexual_assumptions",
            "identity_erasure"
        ],
        "severity_factors": {
            "explicit_homophobia": 1.0,
            "heteronormative_assumptions": 0.6,
            "stereotypes": 0.8,
            "casual_homophobia": 0.7
        }
    },
    
    "political": {
        "description": "Language that shows extreme bias or stereotyping based on political beliefs",
        "subcategories": [
            "political_stereotypes",
            "partisan_bias",
            "political_assumptions",
            "ideological_discrimination"
        ],
        "severity_factors": {
            "political_hatred": 1.0,
            "stereotyping": 0.7,
            "assumptions": 0.5,
            "partisan_language": 0.6
        }
    },
    
    "cultural": {
        "description": "Language that stereotypes or discriminates based on cultural background",
        "subcategories": [
            "cultural_stereotypes",
            "cultural_appropriation",
            "xenophobia",
            "cultural_assumptions",
            "ethnocentrism"
        ],
        "severity_factors": {
            "cultural_hatred": 1.0,
            "stereotyping": 0.8,
            "appropriation": 0.6,
            "assumptions": 0.5
        }
    }
}

# Additional patterns for advanced detection
ADVANCED_PATTERNS = {
    "tone_policing": [
        r"\b(you're being too (aggressive|emotional|angry))\b",
        r"\b(calm down|relax|chill out)\b",
        r"\b(that's not how you should say it)\b"
    ],
    
    "gaslighting_language": [
        r"\b(you're being too sensitive|you're overreacting)\b",
        r"\b(that's not what I meant|you misunderstood)\b",
        r"\b(you're imagining things|that didn't happen)\b"
    ],
    
    "concern_trolling": [
        r"\b(I'm just concerned about|I'm worried that)\b.*\b(your|their)\b",
        r"\b(for your own good|in your best interest)\b",
        r"\b(I'm trying to help you understand)\b"
    ]
}

# Context-specific bias indicators
CONTEXT_INDICATORS = {
    "hiring": {
        "red_flags": [
            "cultural fit", "team player", "communication skills",
            "professional appearance", "leadership potential"
        ],
        "bias_types": ["racial", "gender", "age", "cultural"]
    },
    
    "performance_review": {
        "red_flags": [
            "aggressive", "bossy", "emotional", "difficult",
            "not leadership material", "lacks executive presence"
        ],
        "bias_types": ["gender", "racial", "age"]
    },
    
    "academic": {
        "red_flags": [
            "naturally gifted", "not college material", "articulate",
            "well-spoken", "surprisingly intelligent"
        ],
        "bias_types": ["racial", "socioeconomic", "gender"]
    }
}