"""
A small built-in set of health topics.

Used by the offline model (see offline_llm.py) so the demo works without an
API key. With an OpenAI key the real LLM writes the answers instead.
"""

TOPICS = {
    "heart": {
        "keywords": ["heart", "cardiovascular", "cardiac", "circulation", "blood flow"],
        "answer": (
            "The heart is a muscular organ that pumps blood around the body. It has four "
            "chambers: the right atrium and ventricle send blood to the lungs, and the left "
            "atrium and ventricle pump oxygen-rich blood to the rest of the body. At rest it "
            "usually beats 60 to 100 times a minute. Regular exercise, a balanced diet, not "
            "smoking and keeping blood pressure and cholesterol in check all support heart health."
        ),
    },
    "brain": {
        "keywords": ["brain", "nervous system", "neuron", "memory"],
        "answer": (
            "The brain is the control centre of the nervous system and contains around 86 "
            "billion neurons. The cerebrum handles thinking, memory and emotion, the "
            "cerebellum handles balance and coordination, and the brainstem controls vital "
            "functions such as breathing. Sleep, physical activity, social contact and "
            "mental stimulation all support brain health."
        ),
    },
    "lungs": {
        "keywords": ["lung", "lungs", "respiratory", "breathing", "pulmonary"],
        "answer": (
            "The lungs take in oxygen and remove carbon dioxide. Air travels down the airways "
            "into millions of tiny air sacs called alveoli, where gas exchange with the blood "
            "happens. The diaphragm does most of the work of breathing. Not smoking, staying "
            "active and avoiding polluted air help keep the lungs healthy."
        ),
    },
    "liver": {
        "keywords": ["liver", "hepatic", "bile"],
        "answer": (
            "The liver is the largest internal organ. It processes nutrients, makes bile to "
            "help digest fat, breaks down many drugs and toxins, stores vitamins and helps "
            "control blood sugar. It can regenerate after damage. Limiting alcohol, keeping a "
            "healthy weight and hepatitis vaccination help protect it."
        ),
    },
    "kidneys": {
        "keywords": ["kidney", "kidneys", "renal", "urine"],
        "answer": (
            "The kidneys filter waste and extra water from the blood to make urine. Each one "
            "has about a million filtering units called nephrons. They also help control "
            "blood pressure, balance salts in the body and make a hormone that drives red "
            "blood cell production. Staying hydrated and managing blood pressure and blood "
            "sugar support kidney health."
        ),
    },
    "digestive system": {
        "keywords": ["digestive", "digestion", "stomach", "intestine", "gut"],
        "answer": (
            "The digestive system breaks food down into nutrients the body can absorb. It runs "
            "from the mouth through the oesophagus, stomach and small intestine, where most "
            "absorption happens, to the large intestine, which absorbs water. The liver, "
            "pancreas and gallbladder add bile and enzymes. Fibre, water and regular meals "
            "support good digestion."
        ),
    },
    "immune system": {
        "keywords": ["immune", "immunity", "antibodies", "white blood cells", "vaccine"],
        "answer": (
            "The immune system protects the body from infection. Innate immunity, such as the "
            "skin barrier and inflammation, responds quickly to anything foreign. Adaptive "
            "immunity, made up of T cells, B cells and antibodies, learns to recognise "
            "specific germs and remembers them, which is how vaccines work. Sleep, a balanced "
            "diet and exercise support a healthy immune system."
        ),
    },
    "bones": {
        "keywords": ["bone", "bones", "skeleton", "skeletal", "osteoporosis", "calcium"],
        "answer": (
            "An adult skeleton has 206 bones. Bones support the body, protect organs, store "
            "calcium and make blood cells in the marrow. Bone is living tissue that is "
            "constantly rebuilt, and bone density peaks around age 30. Weight-bearing exercise "
            "and enough calcium and vitamin D help keep bones strong."
        ),
    },
    "diabetes": {
        "keywords": ["diabetes", "diabetic", "blood sugar", "glucose", "insulin"],
        "answer": (
            "Diabetes is a condition where blood sugar stays too high. In type 1 diabetes the "
            "immune system destroys the cells in the pancreas that make insulin. In type 2 "
            "diabetes the body does not respond well to insulin or does not make enough. "
            "Common signs include thirst, passing urine often, tiredness and blurred vision. "
            "It is diagnosed with blood tests and managed with a care team."
        ),
    },
    "blood pressure": {
        "keywords": ["blood pressure", "hypertension"],
        "answer": (
            "Blood pressure is the force of blood against artery walls. It is written as two "
            "numbers: systolic (when the heart beats) over diastolic (between beats). High "
            "blood pressure, or hypertension, often has no symptoms but raises the risk of "
            "heart disease and stroke, which is why regular checks matter. Less salt, regular "
            "exercise and limiting alcohol help."
        ),
    },
    "flu": {
        "keywords": ["flu", "influenza"],
        "answer": (
            "Influenza is a viral infection of the nose, throat and lungs. Typical symptoms "
            "are fever, aches, tiredness, cough and sore throat, and they often come on "
            "suddenly. Most people recover within one to two weeks. A yearly flu vaccine is "
            "the best way to lower the risk."
        ),
    },
    "fever": {
        "keywords": ["fever", "temperature"],
        "answer": (
            "A fever is a body temperature above about 38°C (100.4°F). It is usually a sign "
            "that the body is fighting an infection. Rest and fluids help. A very high fever, "
            "a fever that lasts more than a few days, or a fever in a young baby should be "
            "checked by a healthcare professional."
        ),
    },
    "exercise": {
        "keywords": ["exercise", "physical activity", "workout", "fitness"],
        "answer": (
            "Regular exercise strengthens the heart and lungs, helps control weight and blood "
            "sugar, builds muscle and bone, and improves mood and sleep. Health guidelines "
            "commonly suggest about 150 minutes of moderate activity a week plus "
            "muscle-strengthening activity twice a week."
        ),
    },
}

NO_MATCH_ANSWER = (
    "I'm running in offline demo mode, so I only know a few built-in topics: "
    + ", ".join(sorted(TOPICS))
    + ". Add an OpenAI API key to get full answers from the language model."
)


def find_answer(question):
    """Return the built-in answer whose keywords best match the question."""
    text = question.lower()
    best_topic = None
    best_score = 0

    for topic, info in TOPICS.items():
        score = sum(1 for keyword in info["keywords"] if keyword in text)
        if score > best_score:
            best_topic = topic
            best_score = score

    if best_topic is None:
        return NO_MATCH_ANSWER
    return TOPICS[best_topic]["answer"]
