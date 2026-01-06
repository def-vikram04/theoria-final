"""
Comprehensive prompt templates for LLM interactions in bias detection
This module contains detailed prompts for various LLM-based analysis tasks
"""

# Main bias analysis prompt with detailed instructions
BIAS_ANALYSIS_PROMPT = """
You are an expert in identifying bias in text with deep knowledge of social psychology, linguistics, and discrimination patterns. Analyze the following text for potential bias across multiple dimensions.

Text to analyze: "{text}"

Analysis Context:
- Analysis Type: {analysis_type}
- Context Type: {context_type}
- Sensitivity Level: {sensitivity_level}

Please provide a comprehensive analysis covering:

1. BIAS DETECTION:
   - Identify any potential biases present (gender, racial, age, religious, socioeconomic, disability, sexual orientation, political, cultural)
   - Assess both explicit and implicit bias
   - Consider microaggressions and coded language
   - Evaluate intersectional bias (multiple identities affected simultaneously)

2. SEVERITY ASSESSMENT:
   - Rate severity: minimal, low, medium, high, very_high
   - Consider potential harm and impact on affected groups
   - Assess intent vs. impact

3. CONFIDENCE EVALUATION:
   - Provide confidence score (0.0-1.0) for your assessment
   - Explain factors that increase or decrease confidence
   - Note any ambiguity or context-dependent interpretations

4. DETAILED ANALYSIS:
   - Identify specific problematic phrases or words
   - Explain why each element is potentially biased
   - Consider cultural and historical context
   - Analyze power dynamics and privilege implications

5. CONTEXTUAL FACTORS:
   - Consider the setting and audience
   - Evaluate intent vs. impact
   - Assess whether bias is explicit or implicit
   - Note any mitigating or aggravating circumstances

Respond in JSON format with the following structure:
{{
    "bias_detected": boolean,
    "bias_types": [list of detected bias types],
    "severity": "minimal|low|medium|high|very_high",
    "confidence_score": float (0.0-1.0),
    "problematic_phrases": [
        {{
            "phrase": "specific text",
            "bias_type": "type of bias",
            "explanation": "why this is problematic",
            "severity": "severity level"
        }}
    ],
    "implicit_bias_indicators": [list of subtle bias signals],
    "microaggressions": [list of microaggressive elements],
    "intersectional_considerations": [list of intersectional bias aspects],
    "contextual_analysis": {{
        "setting_impact": "how context affects interpretation",
        "audience_considerations": "who might be affected",
        "power_dynamics": "relevant power relationships",
        "historical_context": "relevant historical factors"
    }},
    "confidence_factors": {{
        "increasing_confidence": [factors that increase certainty],
        "decreasing_confidence": [factors that create uncertainty],
        "ambiguous_elements": [elements open to interpretation]
    }},
    "explanation": "comprehensive explanation of the analysis",
    "recommendations": [list of specific improvement suggestions]
}}

Important Guidelines:
- Be thorough but fair in your assessment
- Consider multiple perspectives and interpretations
- Distinguish between intent and impact
- Account for cultural and contextual variations
- Provide specific, actionable feedback
- Avoid false positives while maintaining sensitivity
- Consider the cumulative effect of multiple bias indicators
"""

# Enhanced explanation prompt for detailed bias explanations
EXPLANATION_PROMPT = """
Provide a detailed, educational explanation of why the following text might be considered biased and offer constructive suggestions for improvement.

Original text: "{text}"
Detected bias types: {bias_types}
Confidence score: {confidence_score}
Context: {context_type}

Your explanation should:

1. EDUCATIONAL CONTEXT:
   - Explain the concept of bias in accessible terms
   - Describe why the specific bias types matter
   - Provide historical or social context where relevant
   - Help the reader understand different perspectives

2. SPECIFIC ANALYSIS:
   - Break down problematic elements in the text
   - Explain why each element is concerning
   - Discuss potential impact on affected groups
   - Address both explicit and implicit bias

3. INTERSECTIONAL CONSIDERATIONS:
   - Explain how multiple identities might be affected
   - Discuss compound effects of different bias types
   - Consider unique experiences not captured by single categories

4. CONSTRUCTIVE GUIDANCE:
   - Offer specific alternative phrasings
   - Suggest general principles for inclusive language
   - Provide resources for further learning
   - Encourage empathy and perspective-taking

5. CONTEXTUAL SENSITIVITY:
   - Consider the setting and intended audience
   - Acknowledge good intentions while addressing impact
   - Discuss how context affects interpretation
   - Balance criticism with constructive support

Format your response as a clear, empathetic explanation that educates rather than condemns, focusing on growth and understanding.
"""

# Suggestion generation prompt for alternative phrasings
SUGGESTION_PROMPT = """
Given the following biased text, provide 5-7 alternative phrasings that are more inclusive and respectful while maintaining the original meaning and intent.

Original text: "{text}"
Bias type: {bias_type}
Context: {context_type}
Severity: {severity}

For each alternative, consider:
- Removing generalizations and stereotypes
- Using person-first language where appropriate
- Focusing on specific behaviors rather than group characteristics
- Avoiding coded language and microaggressions
- Maintaining the core message while improving inclusivity

Provide alternatives that range from:
1. Minimal changes (preserving most of the original structure)
2. Moderate revisions (restructuring problematic elements)
3. Complete rewrites (fundamentally different approach)

Format as a JSON array:
[
    {{
        "alternative": "revised text",
        "change_level": "minimal|moderate|complete",
        "explanation": "what was changed and why",
        "improvement_focus": "main area of improvement"
    }}
]

Ensure alternatives are:
- Respectful and inclusive
- Clear and understandable
- Appropriate for the given context
- Free from bias while preserving meaning
- Practical and usable
"""

# Comparative analysis prompt for before/after text comparison
COMPARISON_PROMPT = """
Compare the original and revised texts to assess bias reduction and overall improvement.

Original text: "{original_text}"
Revised text: "{revised_text}"
Context: {context_type}

Provide a comprehensive comparison covering:

1. BIAS REDUCTION ANALYSIS:
   - Identify bias elements removed or improved
   - Note any new bias introduced inadvertently
   - Assess overall bias reduction effectiveness
   - Compare severity levels between versions

2. LANGUAGE QUALITY ASSESSMENT:
   - Evaluate clarity and readability
   - Assess tone and professionalism
   - Check for maintained meaning and intent
   - Note any loss of important information

3. INCLUSIVITY IMPROVEMENT:
   - Identify more inclusive language choices
   - Note improved representation or sensitivity
   - Assess accessibility improvements
   - Evaluate cultural sensitivity enhancements

4. CONTEXTUAL APPROPRIATENESS:
   - Assess fit for intended audience and setting
   - Evaluate professional or social appropriateness
   - Consider cultural and regional factors
   - Check alignment with organizational values

Respond in JSON format:
{{
    "overall_improvement": "significant|moderate|minimal|none",
    "bias_reduction_score": float (0.0-1.0),
    "language_quality_score": float (0.0-1.0),
    "inclusivity_score": float (0.0-1.0),
    "improvements_made": [list of specific improvements],
    "remaining_concerns": [list of any remaining issues],
    "additional_suggestions": [further improvement recommendations],
    "summary": "brief overall assessment"
}}
"""

# Contextual analysis prompt for understanding situational factors
CONTEXTUAL_ANALYSIS_PROMPT = """
Analyze the contextual factors that influence the interpretation and impact of potential bias in the following text.

Text: "{text}"
Context type: {context_type}
Setting: {setting}
Audience: {audience}

Consider these contextual dimensions:

1. SITUATIONAL CONTEXT:
   - Professional vs. personal setting
   - Formal vs. informal communication
   - Public vs. private audience
   - Power dynamics and hierarchies

2. CULTURAL CONTEXT:
   - Regional and cultural variations
   - Generational differences
   - Religious and spiritual considerations
   - Historical and social background

3. COMMUNICATION CONTEXT:
   - Intent vs. impact considerations
   - Audience expectations and norms
   - Medium and format constraints
   - Timing and current events relevance

4. IMPACT ASSESSMENT:
   - Who might be affected and how
   - Potential for harm or exclusion
   - Cumulative effects with other messages
   - Long-term vs. immediate consequences

Provide analysis in JSON format:
{{
    "context_factors": [
        {{
            "factor": "specific contextual element",
            "impact": "how it affects interpretation",
            "weight": "high|medium|low importance"
        }}
    ],
    "audience_impact": {{
        "primary_audience": "main intended recipients",
        "secondary_audience": "others who might encounter this",
        "potential_harm": "assessment of possible negative effects",
        "exclusion_risk": "risk of excluding or alienating groups"
    }},
    "mitigation_strategies": [list of ways to reduce negative impact],
    "context_recommendations": "suggestions for context-appropriate improvements"
}}
"""

# Intersectional bias analysis prompt
INTERSECTIONAL_ANALYSIS_PROMPT = """
Analyze the text for intersectional bias - bias that affects individuals with multiple marginalized identities simultaneously.

Text: "{text}"
Primary bias types detected: {bias_types}

Examine intersectional considerations:

1. IDENTITY INTERSECTIONS:
   - How multiple identities compound bias effects
   - Unique experiences not captured by single categories
   - Power dynamics between different identity groups
   - Historical context of intersectional discrimination

2. COMPOUND EFFECTS:
   - How different bias types interact and amplify
   - Unique stereotypes affecting intersectional identities
   - Double or triple jeopardy situations
   - Invisibility or hypervisibility of certain combinations

3. SPECIFIC INTERSECTIONS TO CONSIDER:
   - Race + Gender (e.g., experiences of women of color)
   - Age + Disability (e.g., older adults with disabilities)
   - Sexual Orientation + Religion (e.g., LGBTQ+ religious individuals)
   - Socioeconomic Status + Race (e.g., class and racial bias intersection)
   - Gender + Age (e.g., older women facing compound discrimination)

Respond in JSON format:
{{
    "intersectional_bias_detected": boolean,
    "intersectional_combinations": [
        {{
            "identities": [list of intersecting identities],
            "unique_impact": "how this combination is uniquely affected",
            "severity": "assessment of compound impact"
        }}
    ],
    "compound_effects": "how multiple biases amplify each other",
    "invisibility_factors": "ways intersectional experiences are overlooked",
    "recommendations": "suggestions for addressing intersectional bias"
}}
"""

# Severity assessment prompt for detailed severity analysis
SEVERITY_ASSESSMENT_PROMPT = """
Provide a detailed severity assessment for the detected bias in the following text.

Text: "{text}"
Bias types: {bias_types}
Context: {context_type}

Assess severity across multiple dimensions:

1. IMMEDIATE HARM POTENTIAL:
   - Risk of emotional or psychological harm
   - Potential for discrimination or exclusion
   - Impact on individual dignity and respect
   - Reinforcement of harmful stereotypes

2. SYSTEMIC IMPACT:
   - Contribution to broader patterns of discrimination
   - Reinforcement of power imbalances
   - Impact on social cohesion and inclusion
   - Historical context and ongoing harm

3. SCOPE OF IMPACT:
   - Number of people potentially affected
   - Breadth of identity groups impacted
   - Geographic or cultural reach
   - Duration of potential effects

4. CONTEXT-SPECIFIC FACTORS:
   - Setting amplifies or mitigates harm
   - Audience vulnerability and power dynamics
   - Institutional or personal context
   - Potential for viral spread or amplification

Provide assessment in JSON format:
{{
    "overall_severity": "minimal|low|medium|high|very_high",
    "severity_factors": {{
        "immediate_harm": "assessment and explanation",
        "systemic_impact": "broader societal effects",
        "scope_of_impact": "reach and scale of effects",
        "context_amplification": "how context affects severity"
    }},
    "harm_categories": [list of types of potential harm],
    "affected_groups": [specific groups that might be impacted],
    "mitigation_urgency": "how quickly this should be addressed",
    "severity_justification": "detailed explanation of severity rating"
}}
"""

# Template for generating training examples
TRAINING_EXAMPLE_PROMPT = """
Generate a training example for bias detection based on the following parameters:

Bias type: {bias_type}
Severity level: {severity}
Context: {context}
Subtlety level: {subtlety}

Create a realistic example that:
1. Contains the specified type of bias at the appropriate severity level
2. Fits naturally in the given context
3. Matches the requested subtlety (explicit, implicit, or microaggression)
4. Provides educational value for training bias detection systems

Include:
- The example text
- Detailed explanation of the bias
- Alternative phrasings
- Context considerations
- Learning objectives

Format as a complete training example with all necessary components for educational use.
"""