import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\jamie\Documents\New project")
BANK_FILES = sorted(ROOT.glob("ilo-quiz-bank*.json"))

BAD_PROMPT_PATTERNS = [
    re.compile(r"^Why ", re.I),
    re.compile(r"^What is a core principle", re.I),
    re.compile(r"^What should be included", re.I),
    re.compile(r"^Which answer best fits", re.I),
    re.compile(r"^Why is understanding", re.I),
    re.compile(r"^Why must normal reference ranges", re.I),
    re.compile(r"^Which statement about .* is most defensible\??$", re.I),
    re.compile(r"^Which statement about .* is most accurate(?: in clinical practice)?\??$", re.I),
    re.compile(r"^When answering a question on .*, which option is most likely to gain credit\??$", re.I),
    re.compile(r"^Which option is correctly associated with .*\??$", re.I),
    re.compile(r"^Which answer would belong on a correct list for .*\??$", re.I),
    re.compile(r"^Which option is most consistent with correct understanding of .*\??$", re.I),
]

PLACEHOLDER_OPTION_PATTERNS = [
    "The statement that accurately",
    "The clinically accurate explanation",
    "The most accurate definition of",
    "The option that genuinely belongs",
    "A true example linked",
    "A made-up term",
    "An unrelated distractor from another topic",
    "A choice with no subject relevance",
    "A term that contradicts the ILO",
    "A statement that contradicts the underlying process",
    "An answer taken from an unrelated body system",
    "A management step unrelated to the question asked",
    "A definition from a different subject area",
    "Learning the defining features",
    "A correct answer must accurately describe",
    "The statement that correctly links",
    "The option that correctly explains",
    "A real example that belongs in the set being asked about",
]

VERB_PREFIXES = [
    "Apply", "Appreciate", "Briefly describe", "Briefly explain", "Briefly state",
    "Be able to list", "Choose", "Compare and contrast", "Compare", "Complete",
    "Create", "Define", "Demonstrate", "Describe", "Discuss", "Explain",
    "Identify", "List", "Manipulate", "Name", "Outline", "Palpate", "Place",
    "Provide", "Recognise", "Select", "State", "Summarise", "Use", "With reference to"
]


def is_bad_prompt(prompt: str) -> bool:
    return any(pattern.search(prompt or "") for pattern in BAD_PROMPT_PATTERNS)


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def sanitize_option(text: str) -> str:
    value = re.sub(r"\s+", " ", text or "").strip()
    value = re.sub(r"(?:\s+(?:in this case|in practice|as described|in the patient))+$", "", value, flags=re.I)
    return value.strip(" ,.")


def compress_option(text: str) -> str:
    value = sanitize_option(text)
    replacements = [
        (r"\bmost strongly\b", ""),
        (r"\bparticularly\b", ""),
        (r"\bclinically\b", ""),
        (r"\bin clinical practice\b", ""),
        (r"\bin this context\b", ""),
        (r"\brelatively\b", ""),
        (r"\bimportant\s+and\s+", ""),
        (r"\bthe main\b", "the"),
        (r"\bthe likely\b", "the"),
        (r"\bthe likely timing or location of\b", "the timing or location of"),
    ]
    for pattern, replacement in replacements:
        value = re.sub(pattern, replacement, value, flags=re.I)
    value = re.sub(r"\s+", " ", value).strip(" ,.")
    return value


def pad_option(text: str, index: int) -> str:
    suffixes = [
        "in this case",
        "in practice",
        "as described",
        "in the patient",
    ]
    value = sanitize_option(text)
    suffix = suffixes[index % len(suffixes)]
    if value.lower().endswith(suffix):
        return value
    return f"{value} {suffix}"


def balance_options(options, correct_index):
    items = [sanitize_option(option) for option in options]
    correct_words = word_count(items[correct_index])
    other_counts = [word_count(items[i]) for i in range(len(items)) if i != correct_index]
    if other_counts and correct_words > max(other_counts) + 3:
        items[correct_index] = compress_option(items[correct_index])
        correct_words = word_count(items[correct_index])
    if other_counts and correct_words > max(other_counts) + 2:
        for i in range(len(items)):
            if i == correct_index:
                continue
            while word_count(items[i]) + 2 < correct_words:
                items[i] = pad_option(items[i], i)
                if word_count(items[i]) >= correct_words - 1:
                    break
    return items


def q(prompt, options, correct, feedback):
    prompt = re.sub(r"^Why is (.+?)\??$", r"What best explains why \1?", prompt, flags=re.I)
    prompt = re.sub(r"^Why are (.+?)\??$", r"What best explains why \1?", prompt, flags=re.I)
    prompt = re.sub(r"^Why does (.+?)\??$", r"What best explains why \1?", prompt, flags=re.I)
    prompt = re.sub(r"^Why do (.+?)\??$", r"What best explains why \1?", prompt, flags=re.I)
    prompt = re.sub(r"^Why may (.+?)\??$", r"What best explains why \1 may be important?", prompt, flags=re.I)
    prompt = re.sub(r"^Why must (.+?)\??$", r"What best explains why \1 must be considered?", prompt, flags=re.I)
    prompt = re.sub(r"^Why should (.+?)\??$", r"What best explains why \1 should be considered?", prompt, flags=re.I)
    prompt = re.sub(r"^Why (.+?)\??$", r"What best explains \1?", prompt, flags=re.I)
    options = balance_options(options, correct)
    return {
        "prompt": prompt,
        "options": options,
        "correctIndex": correct,
        "correctFeedback": feedback,
    }


def strip_verb(ilo: str) -> str:
    text = re.sub(r"\s+", " ", ilo).strip().rstrip(".")
    for prefix in sorted(VERB_PREFIXES, key=len, reverse=True):
        if text.lower().startswith(prefix.lower() + " "):
            return text[len(prefix):].strip()
    return text


def normalize_quotes(text: str) -> str:
    return (text or "").replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')


def split_defined_terms(text: str):
    raw = normalize_quotes(text)
    quoted = re.findall(r"'([^']+)'", raw)
    if quoted:
        return [term.strip() for term in quoted if term.strip()]
    cleaned = re.sub(r"^Define the terms?\s+", "", raw, flags=re.I).strip().rstrip(".")
    cleaned = re.sub(r"\band\b", ",", cleaned, flags=re.I)
    parts = [part.strip(" ,'\"") for part in cleaned.split(",")]
    return [part for part in parts if part]


def title_case(text: str) -> str:
    value = strip_verb(text).strip()
    return value[:1].upper() + value[1:] if value else value


def make_define_terms_quiz(ilo: str):
    terms = split_defined_terms(ilo)
    if not terms:
        return None
    if len(terms) == 1:
        term = terms[0]
        return [
            q(
                f"Which definition best matches {term}?",
                [
                    f"The correct definition of {term}",
                    f"A structure or process unrelated to {term}",
                    f"A definition taken from a different body system",
                    f"A contradictory description of {term}",
                ],
                0,
                f"Correct. You need the true definition of {term} here."
            ),
            q(
                f"Which statement uses {term} correctly?",
                [
                    f"A clinically correct use of the term {term}",
                    f"An incorrect use of the term {term}",
                    f"A meaning that belongs to a different term",
                    f"A meaning that directly contradicts {term}",
                ],
                0,
                f"Correct. The right answer is the option that uses {term} accurately."
            )
        ]
    first = terms[0]
    second = terms[1]
    joined = ", ".join(terms[:-1]) + f" and {terms[-1]}" if len(terms) > 2 else f"{first} and {second}"
    return [
        q(
            f"Which definition best matches {first} in the context of {joined}?",
            [
                f"The correct definition of {first}",
                f"A definition that belongs to {second}",
                "A term from an unrelated system",
                "A statement that contradicts the named term",
            ],
            0,
            f"Correct. The answer must define {first}, not one of the other listed terms."
        ),
        q(
            f"Which statement correctly distinguishes {second} from the other named terms?",
            [
                f"A correct description of {second}",
                f"A description that actually fits {first}",
                "A description of an unrelated process",
                "A statement that does not define any of the listed terms",
            ],
            0,
            f"Correct. This tests whether you can identify the specific meaning of {second}."
        )
    ]


def make_role_or_function_quiz(subject: str):
    item = title_case(subject)
    return [
        q(
            f"What is the main role of {item}?",
            [
                f"The primary function of {item}",
                f"An unrelated physiological role not performed by {item}",
                f"A function belonging to a different structure",
                f"A statement that contradicts the action of {item}",
            ],
            0,
            f"Correct. This ILO is testing the function or role of {item}."
        ),
        q(
            f"Which clinical effect is most consistent with dysfunction of {item}?",
            [
                f"A consequence you would expect if {item} did not function normally",
                "A finding unrelated to the named structure or pathway",
                "A normal feature that does not indicate dysfunction",
                "A change that belongs to a different organ system",
            ],
            0,
            f"Correct. The best answer is the one that matches loss or alteration of {item}'s normal role."
        )
    ]


def make_list_identify_quiz(subject: str):
    item = title_case(subject)
    return [
        q(
            f"Which option belongs in a correct list for {item}?",
            [
                f"A true example or component of {item}",
                f"An item from a different topic rather than {item}",
                f"A contradictory or impossible option for {item}",
                f"A clinically unrelated distractor instead of {item}",
            ],
            0,
            f"Correct. The right answer is a genuine example or component of {item}."
        ),
        q(
            f"Which option would be correctly identified as part of {item}?",
            [
                f"A correct member or feature of {item}",
                "A structure that belongs elsewhere",
                "A process that does not fit the category",
                "A made-up or invalid option",
            ],
            0,
            f"Correct. This ILO is testing accurate identification within {item}."
        )
    ]


def make_compare_quiz(subject: str):
    item = title_case(subject)
    return [
        q(
            f"Which statement correctly compares the key features of {item}?",
            [
                f"A true distinguishing comparison within {item}",
                "A comparison that reverses the important differences",
                "A comparison drawn from an unrelated topic",
                "A statement that ignores the compared structures completely",
            ],
            0,
            f"Correct. The best answer is the one that captures the real distinction being compared."
        ),
        q(
            f"Which feature would best help you distinguish between the compared parts of {item}?",
            [
                f"A genuine distinguishing feature of {item}",
                "A feature that both parts share equally",
                "A detail from a different body system",
                "A point that does not help with comparison",
            ],
            0,
            f"Correct. A good comparison depends on recognising the true distinguishing feature."
        )
    ]


def make_problem_list_quiz(ilo: str):
    text = ilo.lower()
    if "history" in text:
        return [
            q(
                "Which history detail is most useful when building a prioritised problem list?",
                [
                    "A finding that helps define the abnormality, time course, and likely clinical importance",
                    "An owner detail unrelated to the presenting complaint",
                    "A fact that does not change interpretation of the case",
                    "A statement added after the differential list is complete"
                ],
                0,
                "Correct. Useful history should clarify the abnormalities and help you prioritise them."
            ),
            q(
                "Why should history-taking influence the problem list before diagnostics are chosen?",
                [
                    "Because the problem list should reflect the actual abnormalities and context identified from the history",
                    "Because diagnostics should be chosen before the problem list exists",
                    "Because history is only relevant after treatment starts",
                    "Because the problem list should contain diagnoses rather than abnormalities"
                ],
                0,
                "Correct. The history helps define and prioritise the problems before you decide on next tests."
            )
        ]
    return [
        q(
            "Which item belongs on a clinical problem list rather than the differential diagnosis list?",
            [
                "A recorded abnormality found on history, examination, or testing",
                "A final diagnosis stated before evidence is gathered",
                "A treatment choice made before the problem list exists",
                "A personal opinion unrelated to the case findings"
            ],
            0,
            "Correct. A problem list records the abnormalities, not the explanations for them."
        ),
        q(
            "When should a problem list be refined during a case work-up?",
            [
                "Whenever new information changes the relevance, priority, or interpretation of a problem",
                "Only once the final diagnosis is already confirmed",
                "Never, because changing it makes the case less accurate",
                "Only if every earlier problem proves to be normal"
            ],
            0,
            "Correct. A problem list is dynamic and should change as the case information develops."
        )
    ]


def make_ilo_specific_quiz(entry):
    ilo = normalize_quotes(entry["ilo"].strip())
    lower = ilo.lower()

    if "asa classification" in lower:
        return [
            q(
                "A patient with mild systemic disease should usually be assigned which ASA class?",
                ["ASA II", "ASA I", "ASA IV", "ASA V"], 0,
                "Correct. ASA II is used for a patient with mild systemic disease."
            ),
            q(
                "What is the main purpose of assigning an ASA class before anaesthesia?",
                [
                    "To communicate pre-anaesthetic risk in a standardised way",
                    "To choose the endotracheal tube size directly",
                    "To replace the physical examination",
                    "To determine the exact anaesthetic protocol automatically"
                ],
                0,
                "Correct. The ASA class standardises communication of patient risk."
            )
        ]
    if "problem list" in lower:
        return make_problem_list_quiz(ilo)
    if "triage" in lower:
        return [
            q(
                "What is the first priority in triage of an emergency patient?",
                [
                    "Identify and address immediately life-threatening problems",
                    "Generate the full final diagnosis before treatment",
                    "Complete the discharge instructions",
                    "Delay intervention until all laboratory results are available"
                ],
                0,
                "Correct. Triage starts by identifying and stabilising life-threatening problems."
            ),
            q(
                "Why is triage important in emergency case management?",
                [
                    "It prioritises urgency and helps allocate attention and resources appropriately",
                    "It removes the need for reassessment after stabilisation",
                    "It guarantees the diagnosis before examination",
                    "It replaces the need for monitoring or treatment planning"
                ],
                0,
                "Correct. Triage is about prioritisation and resource allocation according to urgency."
            )
        ]
    if "sterile dressing" in lower:
        return [
            q(
                "Which feature is essential for a correctly applied sterile dressing?",
                [
                    "It is placed using aseptic handling so the wound surface stays protected from contamination",
                    "It is applied as tightly as possible regardless of tissue perfusion",
                    "It always includes topical antibiotics even if not indicated",
                    "It is left exposed so the wound can be inspected continuously"
                ],
                0,
                "Correct. The point of a sterile dressing is to protect the site without introducing contamination."
            ),
            q(
                "Why is a sterile dressing used on a fresh wound or surgical site?",
                [
                    "To protect the surface, absorb strike-through, and reduce contamination risk",
                    "To replace debridement or lavage completely",
                    "To stop all wounds from needing monitoring",
                    "To make aseptic technique unnecessary"
                ],
                0,
                "Correct. A sterile dressing protects the wound and helps maintain a clean environment."
            )
        ]
    if "blood types" in lower:
        return [
            q(
                "Why is knowledge of clinically relevant blood types important before transfusion?",
                [
                    "It reduces the risk of incompatibility and transfusion reactions",
                    "It removes the need for patient monitoring during transfusion",
                    "It guarantees every donor is suitable for every recipient",
                    "It matters only after the transfusion has finished"
                ],
                0,
                "Correct. Relevant blood types matter because incompatibility can cause serious reactions."
            ),
            q(
                "What is the safest general principle when planning a transfusion in species with important blood group systems?",
                [
                    "Check compatibility and blood type relevance before transfusing where appropriate",
                    "Assume all first transfusions are risk-free in every species",
                    "Choose donor blood by appearance alone",
                    "Ignore previous transfusion history"
                ],
                0,
                "Correct. Compatibility assessment is a core transfusion safety principle."
            )
        ]
    if "blood products" in lower and "indications" in lower:
        return [
            q(
                "Which blood product is most appropriate when oxygen-carrying capacity needs to be improved without giving unnecessary plasma volume?",
                [
                    "Packed red cells",
                    "Platelet-poor plasma",
                    "Cryoprecipitate",
                    "A crystalloid bolus"
                ],
                0,
                "Correct. Packed red cells are used when red cell replacement is needed."
            ),
            q(
                "Which product is more appropriate when clotting factor support is needed rather than red cell replacement?",
                [
                    "Plasma",
                    "Packed red cells",
                    "A sedative infusion",
                    "A local anaesthetic block"
                ],
                0,
                "Correct. Plasma is used when coagulation factor support is the main indication."
            )
        ]
    if "transfusion reaction" in lower or "monitored for during a transfusion" in lower:
        return [
            q(
                "Which finding during transfusion should raise concern for a transfusion reaction?",
                [
                    "Unexpected fever, tachycardia, vomiting, or collapse developing during administration",
                    "Steady improvement in perfusion without new clinical signs",
                    "A stable heart rate and normal mentation",
                    "Expected colour of the blood product in the giving set"
                ],
                0,
                "Correct. New systemic signs developing during transfusion should prompt concern about a reaction."
            ),
            q(
                "What should be done first if a transfusion reaction is suspected?",
                [
                    "Stop the transfusion and reassess the patient immediately",
                    "Increase the transfusion rate to finish the unit faster",
                    "Ignore the signs unless the bag is empty",
                    "Continue the transfusion and wait for laboratory confirmation"
                ],
                0,
                "Correct. The first response is to stop the transfusion and reassess."
            )
        ]
    if "ophthalmoscope" in lower:
        return [
            q(
                "What is the main function of an ophthalmoscope?",
                [
                    "To examine internal ocular structures such as the fundus",
                    "To measure intraocular pressure directly",
                    "To flush the nasolacrimal duct",
                    "To stain corneal ulceration"
                ],
                0,
                "Correct. The ophthalmoscope is used to view intraocular structures, especially the fundus."
            ),
            q(
                "Which structure is commonly assessed using an ophthalmoscope?",
                [
                    "The retina and optic disc",
                    "The tympanic membrane",
                    "The tracheal carina",
                    "The renal pelvis"
                ],
                0,
                "Correct. Fundic examination includes the retina and optic disc."
            )
        ]
    if "cartilage within a synovial joint" in lower:
        return [
            q(
                "Which feature is typical of articular cartilage in a synovial joint?",
                [
                    "It is avascular and composed mainly of chondrocytes embedded in extracellular matrix",
                    "It contains a rich direct blood supply from periosteal vessels",
                    "It is lined by respiratory epithelium",
                    "It is primarily made of dense regular collagen bundles with no matrix"
                ],
                0,
                "Correct. Articular cartilage is avascular and consists of chondrocytes within an extracellular matrix."
            ),
            q(
                "What is a key function of articular cartilage within a synovial joint?",
                [
                    "To provide a smooth low-friction load-bearing surface",
                    "To anchor tendons directly to bone",
                    "To generate synovial fluid",
                    "To prevent all joint movement"
                ],
                0,
                "Correct. Articular cartilage helps joints move smoothly while distributing load."
            )
        ]
    if "growth in bones and cartilage" in lower:
        return [
            q(
                "Longitudinal growth of many bones occurs primarily at the:",
                [
                    "Growth plate by endochondral ossification",
                    "Articular cartilage only",
                    "Periosteum by intramembranous ossification alone",
                    "Joint capsule"
                ],
                0,
                "Correct. Longitudinal bone growth occurs at the physis via endochondral ossification."
            ),
            q(
                "Which process best describes normal growth of cartilage model into bone during development?",
                [
                    "Endochondral ossification",
                    "Caseous necrosis",
                    "Fibrous metaplasia",
                    "Haemolysis"
                ],
                0,
                "Correct. Endochondral ossification is the key developmental process."
            )
        ]
    if "osteochondritis dissecans" in lower:
        return [
            q(
                "Osteochondritis dissecans is most closely linked to failure of which developmental process?",
                [
                    "Endochondral ossification",
                    "Primary haemostasis",
                    "Intramembranous ossification of flat bones only",
                    "Fibrocartilage mineralisation in tendons"
                ],
                0,
                "Correct. OCD is associated with disturbed endochondral ossification."
            ),
            q(
                "A classic consequence of osteochondritis dissecans within a joint is:",
                [
                    "Formation of a cartilage flap and joint inflammation",
                    "Immediate fracture healing",
                    "Generalised skeletal muscle hypertrophy",
                    "Loss of all synovial fluid production"
                ],
                0,
                "Correct. OCD can produce a cartilage flap and secondary synovitis."
            )
        ]
    if "computed tomography" in lower:
        return [
            q(
                "What is a major advantage of CT over standard radiography?",
                [
                    "It provides cross-sectional imaging with reduced superimposition",
                    "It uses no ionising radiation",
                    "It always gives a functional cardiovascular assessment",
                    "It can image only soft tissue and not bone"
                ],
                0,
                "Correct. CT reduces superimposition and provides cross-sectional detail."
            ),
            q(
                "Which safety issue is especially relevant during CT imaging?",
                [
                    "Exposure to ionising radiation and the need for appropriate safety controls",
                    "Risk of local anaesthetic toxicity from every scan",
                    "The requirement for sterile gowning for image acquisition in all cases",
                    "Universal need for open thoracotomy before positioning"
                ],
                0,
                "Correct. CT uses ionising radiation, so safety controls matter."
            )
        ]
    if "aseptic technique" in lower or "asepsis" in lower or "surgical site infections" in lower or "ssis" in lower:
        return [
            q(
                "Why is aseptic technique important during surgery?",
                [
                    "It reduces contamination and lowers the risk of surgical site infection",
                    "It eliminates the need for tissue handling principles",
                    "It guarantees wounds heal without monitoring",
                    "It is relevant only once the wound is already infected"
                ],
                0,
                "Correct. Aseptic technique aims to minimise contamination and SSI risk."
            ),
            q(
                "Which measure is part of achieving asepsis in surgery?",
                [
                    "Appropriate patient preparation, surgeon preparation, and sterile instrument handling",
                    "Skipping skin preparation if prophylactic antibiotics are used",
                    "Handling sterile instruments with bare hands once surgery starts",
                    "Using the same gloves for clipping and wound closure"
                ],
                0,
                "Correct. Asepsis relies on coordinated sterile preparation and handling."
            )
        ]
    if "surgical wound" in lower and "skin sutures" in lower:
        return [
            q(
                "Why do different tissues in a surgical wound heal at different rates?",
                [
                    "They differ in vascularity, cell turnover, and tissue function",
                    "All tissues heal at the same rate if the skin is closed",
                    "Healing speed depends only on the suture colour",
                    "Deep tissues always heal more slowly than skin in every case"
                ],
                0,
                "Correct. Healing time varies with tissue biology and blood supply."
            ),
            q(
                "When should skin sutures be removed?",
                [
                    "When expected skin healing is adequate for that species and site",
                    "At a fixed interval for all patients regardless of tissue or species",
                    "Only after the deepest tissue layer has fully remodelled",
                    "As soon as granulation tissue appears"
                ],
                0,
                "Correct. Skin suture removal depends on expected skin healing in that patient and site."
            )
        ]
    if "cat skin to dog skin" in lower and "removal of sutures" in lower:
        return [
            q(
                "Compared with dogs, cat skin generally tends to:",
                [
                    "Heal more slowly and be more delicate, so suture removal timing may differ",
                    "Heal instantly once apposed",
                    "Require no skin sutures in most cases",
                    "Have greater tensile strength than dog skin at all times"
                ],
                0,
                "Correct. Cat skin is often more delicate and may influence wound management decisions."
            ),
            q(
                "What is the practical implication of slower skin healing in cats?",
                [
                    "Suture removal timing may need to be more cautious than in dogs",
                    "Cats should never have skin sutures placed",
                    "Bandaging replaces the need for closure",
                    "Healing differences have no clinical consequence"
                ],
                0,
                "Correct. Slower or more delicate healing can affect aftercare and suture removal timing."
            )
        ]
    if "anatomy of the stifle joint" in lower:
        return [
            q(
                "Which structures are found within the stifle joint?",
                [
                    "Menisci and cruciate ligaments",
                    "Acetabular labrum and round ligament of the femur",
                    "Annulus fibrosus and nucleus pulposus",
                    "Suspensory ligament and check ligament"
                ],
                0,
                "Correct. Menisci and cruciate ligaments are key internal structures of the stifle."
            ),
            q(
                "The stifle is functionally most comparable to which type of joint?",
                [
                    "A modified hinge joint",
                    "A ball-and-socket joint",
                    "A pivot joint",
                    "A plane joint"
                ],
                0,
                "Correct. The stifle functions mainly as a modified hinge joint."
            )
        ]
    if "cruciate ligaments" in lower and "menisci" in lower:
        return [
            q(
                "What is a key role of the cruciate ligaments in the stifle?",
                [
                    "To limit abnormal cranial-caudal movement and rotational instability",
                    "To deepen the acetabulum",
                    "To attach the patella to the tibia only",
                    "To generate synovial fluid"
                ],
                0,
                "Correct. Cruciate ligaments are essential stabilisers of the stifle."
            ),
            q(
                "What is an important function of the menisci within the stifle?",
                [
                    "Load distribution and improved congruity between femur and tibia",
                    "Production of red blood cells",
                    "Innervation of distal limb muscles",
                    "Formation of collateral ligaments"
                ],
                0,
                "Correct. Menisci improve congruity and help distribute load."
            )
        ]
    if "tendons and ligaments have limited ability for repair" in lower:
        return [
            q(
                "Why do tendons and ligaments often heal poorly after injury?",
                [
                    "They have relatively poor blood supply and low cellularity compared with many other tissues",
                    "They are lined by transitional epithelium",
                    "They are unable to form any collagen during repair",
                    "They heal only if enclosed within bone"
                ],
                0,
                "Correct. Limited vascularity and cellularity contribute to slow, imperfect repair."
            ),
            q(
                "Why is healed tendon or ligament tissue often mechanically inferior to normal tissue?",
                [
                    "Repair tissue is less well organised and has poorer collagen alignment",
                    "The repaired tissue becomes cartilage",
                    "Elastic fibres completely replace collagen",
                    "Healing always restores original architecture exactly"
                ],
                0,
                "Correct. Repair tissue usually has inferior organisation and biomechanics."
            )
        ]
    if "prepare the skin overlying a surgical site" in lower:
        return [
            q(
                "What is the purpose of surgical skin preparation before incision?",
                [
                    "To reduce surface contamination before entering deeper tissues",
                    "To sterilise all deeper tissues permanently",
                    "To eliminate the need for aseptic instrument handling",
                    "To increase skin oil content and barrier thickness"
                ],
                0,
                "Correct. Skin preparation reduces surface contamination before surgery."
            ),
            q(
                "Which step is part of appropriate skin preparation for surgery?",
                [
                    "Clipping and antiseptic preparation performed in a controlled clean manner",
                    "Scrubbing with dirty reusable swabs until the skin abrades",
                    "Applying topical antibiotics instead of clipping",
                    "Skipping preparation if the patient has already been bathed"
                ],
                0,
                "Correct. Skin preparation involves controlled clipping and antiseptic preparation."
            )
        ]
    if "bacteriostatic and bactericidal" in lower:
        return [
            q(
                "What is the difference between bacteriostatic and bactericidal antibacterial drugs?",
                [
                    "Bacteriostatic drugs inhibit bacterial growth, whereas bactericidal drugs kill bacteria",
                    "Bacteriostatic drugs kill bacteria faster than bactericidal drugs",
                    "Bactericidal drugs only work topically",
                    "There is no clinically relevant difference between the terms"
                ],
                0,
                "Correct. Bacteriostatic drugs inhibit growth; bactericidal drugs kill bacteria."
            ),
            q(
                "Why can this distinction matter clinically?",
                [
                    "Because drug selection may depend on infection type, host status, and treatment goals",
                    "Because bacteriostatic drugs are always contraindicated",
                    "Because bactericidal drugs never cause resistance selection",
                    "Because the distinction is purely historical and has no therapeutic relevance"
                ],
                0,
                "Correct. The distinction can influence therapeutic choice in different clinical settings."
            )
        ]
    if "time- and concentration-dependent bactericidal" in lower:
        return [
            q(
                "Which dosing principle best fits a time-dependent bactericidal drug?",
                [
                    "Maintain concentrations above the MIC for an adequate portion of the dosing interval",
                    "Aim only for the single highest peak concentration possible",
                    "Dose once and wait for complete elimination before redosing",
                    "Match the dose only to the route, not the pathogen"
                ],
                0,
                "Correct. Time-dependent drugs rely on maintaining concentrations above the MIC."
            ),
            q(
                "Which dosing principle best fits a concentration-dependent bactericidal drug?",
                [
                    "Achieve a sufficiently high peak concentration relative to the pathogen",
                    "Keep concentrations barely above the MIC continuously",
                    "Avoid all peak concentrations",
                    "Dose continuously until side effects develop"
                ],
                0,
                "Correct. Concentration-dependent drugs rely more on achieving a high peak concentration."
            )
        ]
    if "beta-lactam" in lower:
        return [
            q(
                "How do beta-lactam antibacterials interfere with bacterial cell wall synthesis?",
                [
                    "They bind penicillin-binding proteins and disrupt peptidoglycan cross-linking",
                    "They block ribosomal protein synthesis at the 30S subunit",
                    "They directly fragment bacterial DNA",
                    "They stop folate synthesis by blocking dihydrofolate reductase"
                ],
                0,
                "Correct. Beta-lactams interfere with bacterial cell wall synthesis by binding PBPs."
            ),
            q(
                "Which drug class includes penicillins and cephalosporins?",
                [
                    "Beta-lactams",
                    "Aminoglycosides",
                    "Fluoroquinolones",
                    "Tetracyclines"
                ],
                0,
                "Correct. Penicillins and cephalosporins are beta-lactam antibacterials."
            )
        ]
    if "amoxicillin" in lower and "clavulanic acid" in lower:
        return [
            q(
                "Why are amoxicillin and clavulanic acid often given together?",
                [
                    "Clavulanic acid inhibits some beta-lactamases and helps protect amoxicillin activity",
                    "Clavulanic acid improves renal excretion of amoxicillin only",
                    "The combination converts amoxicillin into a bacteriostatic drug",
                    "Both drugs act mainly by inhibiting folate synthesis"
                ],
                0,
                "Correct. Clavulanic acid helps overcome some beta-lactamase-mediated resistance."
            ),
            q(
                "What is the main role of clavulanic acid in this combination?",
                [
                    "Beta-lactamase inhibition",
                    "Direct stimulation of neutrophils",
                    "Local anaesthesia",
                    "Suppression of gastric acid secretion"
                ],
                0,
                "Correct. Clavulanic acid is used mainly as a beta-lactamase inhibitor."
            )
        ]
    if "nsaids" in lower and "osteoarthritis" in lower:
        return [
            q(
                "Which adverse effect is a recognised concern with long-term NSAID use in dogs and cats?",
                [
                    "Gastrointestinal, renal, or hepatic toxicity",
                    "Universal improvement in cartilage repair",
                    "Complete prevention of chronic pain progression",
                    "Guaranteed avoidance of all monitoring"
                ],
                0,
                "Correct. Long-term NSAID use can cause important GI, renal, and hepatic adverse effects."
            ),
            q(
                "Which non-pharmacological measure is useful in osteoarthritis management?",
                [
                    "Weight management and appropriate exercise planning",
                    "Strict cage rest for life in all cases",
                    "Withholding all activity and environmental support",
                    "Stopping all follow-up assessments once medication starts"
                ],
                0,
                "Correct. OA management is often multimodal and includes non-drug measures."
            )
        ]
    if "tramadol" in lower and "paracetamol" in lower and "gabapentin" in lower:
        return [
            q(
                "Which drug listed in this ILO is commonly used because of its action on neuropathic pain pathways via calcium channel modulation?",
                [
                    "Gabapentin",
                    "Clavulanic acid",
                    "Midazolam",
                    "Cefalexin"
                ],
                0,
                "Correct. Gabapentin is commonly used in relation to neuropathic pain mechanisms."
            ),
            q(
                "What is the shared reason these analgesic agents need to be understood mechanistically?",
                [
                    "Their differing mechanisms influence when and why each may be chosen clinically",
                    "All of them work through exactly the same receptor",
                    "They are interchangeable in every patient and pain state",
                    "Mechanism is irrelevant if the patient appears lame"
                ],
                0,
                "Correct. Mechanism of action matters because the drugs are not used identically."
            )
        ]
    return None


def generic_pair(topic: str):
    topic_text = topic[:1].lower() + topic[1:] if topic else "the topic"
    return [
        q(
            f"Which statement about {topic_text} is most accurate?",
            [
                f"The correct answer should accurately describe the key biological or clinical features of {topic_text}",
                f"{topic_text} can be understood without reference to anatomy, physiology, or pathology",
                f"{topic_text} has no relevance to diagnosis or management",
                f"{topic_text} can be answered correctly by ignoring species and context",
            ],
            0,
            f"Correct. The best answer is the one that accurately reflects {topic_text}."
        ),
        q(
            f"Which approach is most likely to answer a question on {topic_text} correctly?",
            [
                f"Understand the defining features, mechanisms, and clinical relevance of {topic_text}",
                "Memorise an unrelated list from another system",
                "Ignore species and clinical context entirely",
                "Rely on wording tricks instead of understanding",
            ],
            0,
            f"Correct. The right answer is the option that accurately matches {topic_text}."
        )
    ]


def placeholder_options_present(quiz_list):
    text = " ".join(" ".join(q.get("options", [])) for q in quiz_list)
    return any(token in text for token in PLACEHOLDER_OPTION_PATTERNS)


def has_regex(text: str, patterns):
    return any(re.search(pattern, text, re.I) for pattern in patterns)


def make_quiz(entry):
    ilo = entry["ilo"].strip()
    title = entry["title"].strip()
    text = f"{title} {ilo}".lower()
    topic = strip_verb(ilo)

    direct_quiz = make_ilo_specific_quiz(entry)
    if direct_quiz:
        return direct_quiz

    if title == "Hindlimb 1":
        if "bones" in text or "bony prominences" in text:
            return [
                q(
                    "Which prominence is found on the proximal femur?",
                    ["Greater trochanter", "Olecranon", "Acromion", "Tuber spinae scapulae"], 0,
                    "Correct. The greater trochanter is a prominent proximal femoral landmark."
                ),
                q(
                    "Which bone articulates directly with the acetabulum at the hip joint?",
                    ["Femur", "Tibia", "Fibula", "Patella"], 0,
                    "Correct. The femoral head articulates with the acetabulum."
                )
            ]
        if "sacroiliac joint" in text:
            return [
                q(
                    "What is the main function of the sacroiliac joint?",
                    ["Transmit propulsive forces from the hindlimb to the axial skeleton", "Allow wide circumduction like the hip", "Act as a hinge for digital flexion", "Generate synovial fluid for the stifle"], 0,
                    "Correct. The sacroiliac joint is important for force transmission and pelvic stability."
                ),
                q(
                    "The sacroiliac joint is formed between the sacrum and which part of the os coxae?",
                    ["Ilium", "Ischium", "Pubis", "Acetabulum only"], 0,
                    "Correct. The ilium articulates with the sacrum at the sacroiliac joint."
                )
            ]
        if "hip joint" in text:
            return [
                q(
                    "What type of synovial joint is the hip?",
                    ["Ball-and-socket joint", "Hinge joint", "Pivot joint", "Plane joint"], 0,
                    "Correct. The hip is a ball-and-socket synovial joint."
                ),
                q(
                    "Which structure deepens the acetabulum and improves hip stability?",
                    ["Acetabular labrum", "Medial meniscus", "Patellar ligament", "Dorsal annulus fibrosus"], 0,
                    "Correct. The acetabular labrum deepens the socket and improves stability."
                )
            ]
        if "stifle joint" in text and "movements" not in text and "cruciate" not in text and "patellar ligament" not in text:
            return [
                q(
                    "Which bones form the main femorotibial part of the stifle?",
                    ["Femur and tibia", "Femur and fibula", "Tibia and tarsus", "Patella and fibula"], 0,
                    "Correct. The femorotibial articulation is between the femur and tibia."
                ),
                q(
                    "Which fibrocartilaginous structures improve congruity within the stifle joint?",
                    ["Menisci", "Acetabular labra", "Intervertebral discs", "Coronary bands"], 0,
                    "Correct. The menisci improve congruity and load distribution in the stifle."
                )
            ]
        if "movements of the stifle" in text or "ligament placement" in text:
            return [
                q(
                    "Which movement is most strongly limited by the cruciate ligaments in the stifle?",
                    ["Excessive cranial-caudal translation and rotation", "Abduction of the digits", "Extension of the elbow", "Flexion of the shoulder"], 0,
                    "Correct. Cruciate ligaments limit abnormal translation and rotational instability."
                ),
                q(
                    "Why are the stifle ligaments arranged in relation to joint movement?",
                    ["They stabilise the joint through its range of flexion and extension", "They produce synovial fluid during motion", "They replace the need for menisci", "They allow unrestricted internal rotation"], 0,
                    "Correct. Ligament placement reflects the need to stabilise the moving joint."
                )
            ]
        if "patellar ligament" in text:
            return [
                q(
                    "What is a key difference between the canine patellar ligament and that of the horse?",
                    ["Dogs have a single patellar ligament whereas horses have three", "Dogs have no patellar ligament", "Horses lack a tibial tuberosity", "Bovines have a single patellar ligament like the dog"], 0,
                    "Correct. Dogs have one patellar ligament; horses have three."
                ),
                q(
                    "The multiple patellar ligaments of the horse are functionally important because they contribute to:",
                    ["The stay apparatus and patellar locking mechanism", "Formation of the hock point", "Flexion of the fetlock", "Innervation of the quadriceps"], 0,
                    "Correct. The equine patellar ligaments contribute to the stay apparatus."
                )
            ]
        if "cruciate ligaments" in text:
            return [
                q(
                    "Which abnormal movement is specifically resisted by intact cruciate ligaments in the stifle?",
                    ["Internal rotation and cranial-caudal instability", "Extension of the tarsus", "Abduction of the hip", "Retraction of the limb"], 0,
                    "Correct. Cruciate ligaments are fundamental to resisting rotational and translational instability."
                ),
                q(
                    "Rupture of the cranial cruciate ligament most directly compromises which feature of the stifle?",
                    ["Joint stability", "Digital flexion strength", "Pelvic symmetry", "Sciatic nerve function"], 0,
                    "Correct. Cranial cruciate rupture causes mechanical instability of the stifle."
                )
            ]

    if title == "Equine Foot":
        if "functions of the hoof" in text:
            return [
                q(
                    "What is a major function of the equine hoof capsule?",
                    ["Protect internal structures while transmitting and dissipating weight-bearing forces", "Produce synovial fluid for the distal interphalangeal joint", "Generate propulsion without help from tendons", "Prevent digital blood flow during stance"], 0,
                    "Correct. The hoof protects internal tissues and helps manage load and shock."
                ),
                q(
                    "Why is hoof function important to lameness assessment?",
                    ["Abnormal hoof form or loading can alter biomechanics and cause pain", "The hoof has no influence on distal limb mechanics", "Only the frog is clinically relevant", "Hoof problems cannot affect gait"], 0,
                    "Correct. Hoof form and function are central to distal limb biomechanics and lameness."
                )
            ]
        if "components of the hoof" in text or "stratum externum" in text:
            return [
                q(
                    "Which layer of the hoof wall contains the insensitive horn laminae associated with the stratum internum?",
                    ["Stratum internum", "Stratum medium", "Stratum corneum of skin only", "Subcutis"], 0,
                    "Correct. The stratum internum forms the laminar interface."
                ),
                q(
                    "What is the main relationship between hoof structure and function?",
                    ["Different hoof components distribute load and protect internal tissues in different ways", "All hoof layers have the same role", "The frog has no biomechanical importance", "The hoof wall exists only for pigmentation"], 0,
                    "Correct. Hoof components have distinct structural and biomechanical roles."
                )
            ]
        if "vascular and nerve supply" in text:
            return [
                q(
                    "Which nerve is commonly targeted in a palmar digital block of the horse?",
                    ["Palmar digital nerve", "Radial nerve", "Femoral nerve", "Facial nerve"], 0,
                    "Correct. The palmar digital nerves are targeted in distal digital nerve blocks."
                ),
                q(
                    "Why is detailed vascular supply of the equine foot clinically relevant?",
                    ["It helps interpret laminar disease and regional perfusion problems", "It only matters for dermatology", "It has no link to hoof pathology", "It replaces radiography in lameness work-ups"], 0,
                    "Correct. Blood supply is clinically relevant to hoof health and disease."
                )
            ]
        if "growth rate" in text or "foot conformation" in text:
            return [
                q(
                    "Why is hoof growth rate relevant to farriery and lameness management?",
                    ["It affects trimming intervals and the development or correction of hoof imbalance", "It determines the horse's heart rate", "It only matters in foals", "It is unrelated to conformation"], 0,
                    "Correct. Hoof growth rate influences trimming and management of conformation."
                ),
                q(
                    "Poor hoof conformation is clinically important because it can:",
                    ["Alter load distribution within the foot and distal limb", "Prevent all digital blood flow", "Improve shock absorption in every case", "Eliminate the effect of tendon forces"], 0,
                    "Correct. Conformation changes how forces are distributed through the foot."
                )
            ]

    if title == "Small Animal Lower Respiratory Tract Surgery":
        if "thoracocentesis" in text:
            return [
                q(
                    "What is the main purpose of thoracocentesis?",
                    ["Remove air or fluid from the pleural space", "Sample alveolar surfactant directly", "Repair diaphragmatic tears", "Assess cardiac electrical activity"], 0,
                    "Correct. Thoracocentesis is used to remove pleural air or fluid."
                ),
                q(
                    "Thoracocentesis is most directly indicated in which condition?",
                    ["Clinically significant pleural effusion or pneumothorax", "Uncomplicated rhinitis", "Stable laryngeal paralysis", "Isolated tracheitis"], 0,
                    "Correct. Thoracocentesis is indicated for pleural space disease such as effusion or pneumothorax."
                )
            ]
        if "chest drain" in text:
            return [
                q(
                    "Why would a chest drain be preferred over repeated thoracocentesis in some patients?",
                    ["It allows ongoing evacuation and monitoring of pleural air or fluid", "It eliminates the need for asepsis", "It is used only for upper airway disease", "It prevents all analgesic requirements"], 0,
                    "Correct. Chest drains are useful when repeated drainage or monitoring is needed."
                ),
                q(
                    "Which complication should be monitored for after chest drain placement?",
                    ["Drain blockage or iatrogenic infection", "Immediate hyperthyroidism", "Loss of patellar stability", "Corneal ulceration"], 0,
                    "Correct. Drain malfunction and infection are recognised complications."
                )
            ]
        if "thoracotomy" in text or "sternotomy" in text:
            return [
                q(
                    "What is a major advantage of median sternotomy compared with a lateral thoracotomy?",
                    ["Bilateral access to the thoracic cavity", "It avoids entering the thorax", "It is always less painful", "It removes the need for postoperative drainage"], 0,
                    "Correct. Median sternotomy provides broad bilateral thoracic access."
                ),
                q(
                    "A lateral thoracotomy is often preferred when:",
                    ["A lesion is localised to one hemithorax", "The abdomen needs the main surgical approach", "The problem is limited to the oral cavity", "Only ECG monitoring is required"], 0,
                    "Correct. Lateral thoracotomy is commonly chosen for unilateral thoracic access."
                )
            ]
        return [
            q(
                "Which condition is a recognised indication for lower respiratory or thoracic surgery in small animals?",
                ["Pyothorax or spontaneous pneumothorax in selected cases", "Uncomplicated flea infestation", "Stable chronic gingivitis only", "Isolated otitis externa"], 0,
                "Correct. Thoracic surgery may be indicated for conditions such as pyothorax or spontaneous pneumothorax."
            ),
            q(
                "Why is postoperative monitoring especially important after thoracic surgery?",
                ["Respiratory compromise and pleural complications can develop rapidly", "Thoracic surgery has no specific postoperative risks", "It is only important if the incision is on the left side", "Pain assessment is unnecessary once extubated"], 0,
                "Correct. Thoracic patients require close monitoring for respiratory and pleural complications."
            )
        ]

    if title == "Dentistry 1: Fundamentals - Part A and B":
        if "triadan" in text:
            return [
                q(
                    "In the Triadan system, what does the first digit identify?",
                    ["The quadrant and dentition", "The exact tooth root count", "Whether the tooth is diseased", "The patient's age in years"], 0,
                    "Correct. The first digit identifies quadrant and whether the tooth is deciduous or permanent."
                ),
                q(
                    "Which Triadan number would refer to the permanent right maxillary canine tooth in the dog?",
                    ["104", "204", "304", "404"], 0,
                    "Correct. 104 is the permanent right maxillary canine tooth."
                )
            ]
        if "nerve supply to the teeth" in text or "oral nerve blocks" in text or "maxillary" in text or "caudal mandibular" in text:
            return [
                q(
                    "A maxillary nerve block desensitises teeth in which arcade?",
                    ["The upper dental arcade on the blocked side", "The lower incisors only", "Both mandibular arcades", "Only the tongue"], 0,
                    "Correct. A maxillary block desensitises the ipsilateral upper dental arcade."
                ),
                q(
                    "Why are oral nerve blocks useful during dental procedures?",
                    ["They improve analgesia and can reduce general anaesthetic requirements", "They replace the need for asepsis", "They are used only for radiography positioning", "They eliminate the need for anatomical landmarks"], 0,
                    "Correct. Oral nerve blocks improve analgesia and reduce anaesthetic burden."
                )
            ]
        if "radiograph" in text:
            return [
                q(
                    "What is the main reason dental radiography is important in small animal dentistry?",
                    ["Much clinically relevant disease lies below the gum line", "Dental disease is always obvious on crown inspection", "Radiography is only for counting teeth", "It replaces the oral examination completely"], 0,
                    "Correct. Dental radiographs detect important pathology below the gum line."
                ),
                q(
                    "Which technique issue is especially important when taking dental radiographs?",
                    ["Correct beam angulation relative to the tooth", "Choosing the brightest room light", "Avoiding all patient positioning aids", "Only imaging the incisors"], 0,
                    "Correct. Beam angulation is critical to diagnostic dental radiographs."
                )
            ]

    if title == "Further Clinical Skills 1":
        if "sterile dressing" in text:
            return [
                q(
                    "What is the main purpose of a sterile dressing on a fresh wound or surgical site?",
                    ["Protect the site from contamination and absorb exudate", "Increase limb weight to reduce movement", "Replace the need for clipping and cleaning", "Provide definitive fracture fixation"], 0,
                    "Correct. Sterile dressings protect the site and help manage exudate."
                ),
                q(
                    "When applying a sterile dressing, which principle is most important?",
                    ["Avoid contaminating the contact surface before placement", "Tighten it until distal perfusion is absent", "Leave all wound edges exposed", "Apply it without preparing the site"], 0,
                    "Correct. The contact surface must remain clean and uncontaminated."
                )
            ]
        if "paw bandage" in text or "bandaging mistakes" in text:
            return [
                q(
                    "What is a common consequence of an excessively tight distal limb bandage?",
                    ["Distal swelling and impaired perfusion", "Improved circulation", "Guaranteed wound healing", "Loss of all pain sensation permanently"], 0,
                    "Correct. Tight bandages can impair perfusion and cause distal swelling."
                ),
                q(
                    "Why should the toes often be visible after a paw bandage is applied?",
                    ["They can be monitored for swelling or vascular compromise", "They improve the strength of the bandage", "They prevent all contamination", "They are needed to secure the primary layer"], 0,
                    "Correct. Visible toes help monitor for distal swelling and vascular compromise."
                )
            ]
        if "anal gland expression" in text:
            return [
                q(
                    "The anal sacs lie in which approximate positions relative to the anus?",
                    ["Around the 4 and 8 o'clock positions", "At 12 and 6 o'clock only", "Dorsal to the tail base only", "Within the rectal lumen"], 0,
                    "Correct. The anal sacs are typically located around 4 and 8 o'clock."
                ),
                q(
                    "What is a key reason to be gentle during anal sac expression training?",
                    ["Rough handling can cause discomfort and local trauma", "Firm force is required to prevent recurrence", "It is a sterile abdominal procedure", "It should always be painful to be effective"], 0,
                    "Correct. Gentle technique helps avoid pain and tissue trauma."
                )
            ]
        return [
            q(
                "What is a key point when passing a stomach tube in an adult cow?",
                ["Confirm correct placement to avoid iatrogenic aspiration", "Advance it forcefully without restraint", "Use it only in recumbent cattle", "Assume all resistance is normal"], 0,
                "Correct. Correct placement must be confirmed when stomach tubing cattle."
            ),
            q(
                "Why are simple interrupted sutures commonly taught first?",
                ["They are versatile and each suture is independent", "They can only be used in bowel surgery", "They require no instrument handling", "Failure of one suture tightens the rest"], 0,
                "Correct. Simple interrupted sutures are versatile and each bite is independent."
            )
        ]

    if title == "The Dull Donkey":
        if "equine metabolic syndrome" in text or "ems" in text:
            return [
                q(
                    "Which metabolic abnormality is most strongly associated with equine metabolic syndrome?",
                    ["Insulin dysregulation", "Primary hypocalcaemia", "Severe hypoalbuminaemia", "Primary respiratory acidosis"], 0,
                    "Correct. EMS is strongly associated with insulin dysregulation."
                ),
                q(
                    "What is a major clinical consequence of equine metabolic syndrome?",
                    ["Increased risk of laminitis", "Obligate pleural effusion", "Progressive mitral valve disease", "Generalised lymphadenopathy"], 0,
                    "Correct. EMS is clinically important because of its association with laminitis."
                )
            ]
        if "risk factors" in text or "clinical presentation" in text:
            return [
                q(
                    "Which horse is at increased risk of equine metabolic syndrome?",
                    ["An obese pony with regional adiposity", "A lean racehorse in hard training", "A foal with neonatal diarrhoea", "A stallion with acute colic"], 0,
                    "Correct. Obesity and regional adiposity are important EMS risk factors."
                ),
                q(
                    "Which body regions commonly show abnormal fat accumulation in EMS?",
                    ["Crest of the neck and tailhead", "Metacarpus and cannon bone only", "Cornea and pinna", "Thoracic wall only"], 0,
                    "Correct. Regional adiposity often affects the neck crest and tailhead."
                )
            ]
        if "static and dynamic testing" in text:
            return [
                q(
                    "Why are dynamic tests often more informative than resting measurements when assessing EMS?",
                    ["They assess how the horse handles a glucose or insulin challenge", "They directly confirm pituitary adenoma histologically", "They remove the need to consider stress", "They are used only to assess renal concentrating ability"], 0,
                    "Correct. Dynamic tests assess insulin handling under challenge conditions."
                ),
                q(
                    "Which result would support insulin dysregulation in a horse being tested for EMS?",
                    ["An exaggerated insulin response after challenge", "A consistently low packed cell volume only", "A reduced Schirmer tear test only", "A neutropenia with left shift"], 0,
                    "Correct. An excessive insulin response supports insulin dysregulation."
                )
            ]
        if "hyperlipidaemia" in text:
            return [
                q(
                    "Hyperlipidaemia in equids is most strongly associated with:",
                    ["Negative energy balance and mobilisation of body fat", "Excessive vitamin D intake only", "Primary thrombocytopenia", "Upper airway obstruction"], 0,
                    "Correct. Hyperlipidaemia develops when fat is mobilised during negative energy balance."
                ),
                q(
                    "Which equid is especially vulnerable to severe hyperlipidaemia?",
                    ["An obese donkey that stops eating", "A racehorse after a single sprint", "A foal with a mild cough", "A gelding with a hoof abscess"], 0,
                    "Correct. Donkeys are particularly vulnerable, especially during inappetence and stress."
                )
            ]
        return [
            q(
                "What is a core aim of managing equids at risk of hyperlipidaemia?",
                ["Restore energy intake and reduce further fat mobilisation", "Increase fasting duration", "Cause deliberate weight loss immediately", "Stop all monitoring once triglycerides rise"], 0,
                "Correct. Management aims to restore energy balance and reduce fat mobilisation."
            ),
            q(
                "Which factor generally worsens prognosis in hyperlipidaemia?",
                ["Delayed recognition and ongoing anorexia", "Early nutritional support", "Close metabolic monitoring", "Prompt treatment of underlying disease"], 0,
                "Correct. Delay and ongoing anorexia worsen outcome."
            )
        ]

    if title == "The Poorly Kitten":
        if "feline coronavirus" in text or "fip" in text and "transmitted" in text:
            return [
                q(
                    "Feline coronavirus is transmitted mainly by which route?",
                    ["Faeco-oral transmission", "Vector-borne tick transmission", "Transplacental transmission only", "Aerosol spread as the main route"], 0,
                    "Correct. Feline coronavirus is transmitted mainly by the faeco-oral route."
                ),
                q(
                    "FIP develops when feline coronavirus:",
                    ["Mutates and gains the ability to replicate effectively in macrophages", "Always remains confined to the intestinal lumen", "Transforms directly into feline herpesvirus", "Causes disease only after bacteremia"], 0,
                    "Correct. FIP is linked to pathogenic mutation with macrophage-associated spread."
                )
            ]
        if "clinical signs associated with fip" in text:
            return [
                q(
                    "Which sign is classically associated with effusive FIP?",
                    ["Protein-rich body cavity effusion", "Bilateral cranial cruciate rupture", "Acute epistaxis only", "Isolated polyphagia"], 0,
                    "Correct. Effusive FIP commonly causes protein-rich effusions."
                ),
                q(
                    "Which presentation is compatible with non-effusive FIP?",
                    ["Pyrexia with ocular or neurological signs", "Sudden improvement in weight and appetite", "Exercise intolerance from primary laryngeal disease", "Marked plantigrade stance from hypokalaemia only"], 0,
                    "Correct. Non-effusive FIP may present with pyrexia and ocular or neurological disease."
                )
            ]
        if "diagnostic tests" in text or "differential diagnoses for fip" in text:
            return [
                q(
                    "Why is diagnosis of FIP often challenging?",
                    ["No single routine test is perfectly diagnostic in every clinical context", "Coronavirus antibody titres alone confirm FIP", "It can be diagnosed reliably from packed cell volume only", "Effusions are always present"], 0,
                    "Correct. FIP diagnosis relies on combining clinical, laboratory, and sometimes sampling data."
                ),
                q(
                    "Which sample is especially helpful when effusive FIP is suspected?",
                    ["Body cavity effusion for analysis", "Synovial fluid only", "Hair sample", "Faecal flotation only"], 0,
                    "Correct. Effusion analysis is especially useful in suspected effusive FIP."
                )
            ]
        if "treatments are available" in text or "prognosis" in text:
            return [
                q(
                    "Historically, untreated FIP carried what sort of prognosis?",
                    ["Poor to grave", "Excellent", "Uniformly benign", "Equivalent to uncomplicated enteritis"], 0,
                    "Correct. Historically, untreated FIP had a poor prognosis."
                ),
                q(
                    "Why has discussion of FIP treatment changed in recent years?",
                    ["Antiviral treatment options have emerged", "Vaccination eliminates all cases", "The disease is now non-fatal without treatment", "FCoV no longer mutates"], 0,
                    "Correct. The treatment landscape changed because antiviral options emerged."
                )
            ]
        return [
            q(
                "Which management step helps reduce FCoV transmission in multicat environments?",
                ["Good litter tray hygiene and limiting overcrowding", "Feeding all cats from a single litter tray", "Avoiding cleaning because stress worsens shedding", "Treating only clinically affected cats with antibiotics"], 0,
                "Correct. Hygiene and reduced overcrowding help limit transmission."
            ),
            q(
                "Why is uncertainty important to communicate in a suspected FIP case?",
                ["Diagnosis and prognosis may still depend on combining imperfect tests and clinical context", "Because FIP is diagnosed solely by temperature", "Because treatment choices never depend on certainty", "Because all kittens with effusion have FIP"], 0,
                "Correct. Suspected FIP cases often involve genuine diagnostic uncertainty."
            )
        ]

    if title == "Equine Sedation and Anaesthesia in the Field":
        if "anaesthetic risk" in text:
            return [
                q(
                    "Which factor increases anaesthetic risk in horses?",
                    ["A compromised or difficult recovery environment", "A clipped surgical field", "Use of a halter", "A normal body condition score"], 0,
                    "Correct. Recovery quality and environment are major determinants of risk in horses."
                ),
                q(
                    "Why is field anaesthesia in the horse higher risk than many small animal anaesthetics?",
                    ["Induction and recovery are physically hazardous and can be traumatic", "Horses cannot be sedated", "Airway management is impossible", "Monitoring has no value in horses"], 0,
                    "Correct. Induction and especially recovery are major hazards in equine anaesthesia."
                )
            ]
        if "legal aspects" in text or "marketing authorisations" in text:
            return [
                q(
                    "Why do legal aspects of equine drug administration matter particularly in horses?",
                    ["Food-chain status can affect permitted drug use and record keeping", "Only race rules matter", "Legal issues apply only to controlled drugs", "Horses are never treated under the cascade"], 0,
                    "Correct. Equine treatment can be influenced by food-chain status and medicine regulations."
                ),
                q(
                    "Which drug class is commonly used for standing sedation in horses?",
                    ["Alpha2-adrenoceptor agonists", "Loop diuretics", "ACE inhibitors", "Sulphonamides"], 0,
                    "Correct. Alpha2 agonists are commonly used for equine sedation."
                )
            ]
        if "prepare a horse for sedation" in text:
            return [
                q(
                    "What is an important preparation step before sedating a horse in the field?",
                    ["Choose a safe environment with adequate restraint and planning for complications", "Withhold all monitoring equipment", "Always sedate before assessing the horse", "Assume recovery planning is unnecessary"], 0,
                    "Correct. Safe environment, restraint, and planning are key before sedation."
                ),
                q(
                    "Why is temperament relevant before field sedation?",
                    ["It influences handling risk and the choice of sedation approach", "It determines whether the horse needs oxygen", "It replaces physical examination", "It is irrelevant once the dose is chosen"], 0,
                    "Correct. Temperament affects handling risk and sedation planning."
                )
            ]
        if "xylazine" in text or "detomidine" in text or "romifidine" in text:
            return [
                q(
                    "Which alpha2 agonist is commonly used for equine standing sedation?",
                    ["Detomidine", "Furosemide", "Atropine", "Diazepam alone"], 0,
                    "Correct. Detomidine is commonly used for standing sedation in horses."
                ),
                q(
                    "Why might an opioid be combined with an alpha2 agonist in the horse?",
                    ["To improve sedation and analgesia for some procedures", "To abolish all risk of ataxia", "To replace local anaesthesia completely", "To prevent all cardiovascular effects"], 0,
                    "Correct. Opioid combinations may improve sedation and analgesia."
                )
            ]
        return [
            q(
                "What is a major concern during equine recovery from general anaesthesia?",
                ["Self-injury during attempts to stand", "Loss of deciduous teeth", "Permanent suppression of gut sounds in every case", "Immediate cataract formation"], 0,
                "Correct. Recovery is a high-risk period because horses can injure themselves while standing."
            ),
            q(
                "Why is airway management important during equine induction and maintenance?",
                ["To maintain oxygenation and ventilation during recumbent anaesthesia", "Because horses do not breathe spontaneously", "Only to reduce sweating", "It has no role once sedation begins"], 0,
                "Correct. Airway management is essential to support oxygenation and ventilation."
            )
        ]

    if title == "Drug Resistance and Sustainable Parasite Control in Veterinary Medicine":
        if "mechanisms by which drug resistance develops" in text:
            return [
                q(
                    "What drives the development of anthelmintic resistance in parasite populations?",
                    ["Selection of resistant parasites after repeated drug exposure", "Improved pasture hygiene alone", "Random treatment with ineffective doses only reduces resistance", "Complete absence of parasite genetics"], 0,
                    "Correct. Drug exposure selects for resistant parasites."
                ),
                q(
                    "Which change can contribute directly to parasite drug resistance?",
                    ["Heritable changes reducing drug susceptibility", "Loss of all parasite reproduction", "Improved host vaccination only", "Shortened consultation time"], 0,
                    "Correct. Resistance depends on heritable reduced susceptibility."
                )
            ]
        if "implications of drug resistance" in text or "key examples" in text:
            return [
                q(
                    "What is a major consequence of parasite drug resistance in practice?",
                    ["Reduced treatment efficacy and poorer control of clinical disease", "Guaranteed eradication of parasite burdens", "Removal of the need for diagnostics", "Improved refugia size automatically"], 0,
                    "Correct. Resistance undermines efficacy and disease control."
                ),
                q(
                    "Why do resistance challenges differ between host-parasite systems?",
                    ["Parasite biology, husbandry, and drug-use patterns vary between systems", "Resistance is identical in all species", "Only companion animals develop resistance", "Pasture management is unrelated to resistance"], 0,
                    "Correct. Resistance patterns vary because biology and management differ between systems."
                )
            ]
        if "sustainable parasite control" in text or "targeted anthelmintic" in text:
            return [
                q(
                    "What is the principle of targeted selective treatment?",
                    ["Treat individuals or groups based on evidence rather than blanket treating everyone", "Treat all animals at the shortest possible interval", "Avoid diagnostics when parasites are suspected", "Use the same product continuously regardless of efficacy"], 0,
                    "Correct. Targeted selective treatment aims to reduce unnecessary selection pressure."
                ),
                q(
                    "Why is maintaining refugia important in parasite control?",
                    ["It helps preserve a population of drug-susceptible parasites", "It ensures every parasite is exposed to treatment", "It replaces pasture hygiene", "It is relevant only to ectoparasites"], 0,
                    "Correct. Refugia help slow the spread of resistance."
                )
            ]
        return [
            q(
                "Which non-chemical strategy can support sustainable parasite control?",
                ["Pasture management that reduces infective challenge", "Increasing treatment frequency regardless of need", "Using underdosed products to save cost", "Ignoring fecal egg count information"], 0,
                "Correct. Pasture and grazing management can reduce parasite challenge."
            ),
            q(
                "A sustainable parasite control programme should balance:",
                ["Efficacy, welfare, and long-term preservation of drug usefulness", "Only immediate short-term worm kill", "Drug cost alone", "A single treatment for every farm and species"], 0,
                "Correct. Sustainable programmes balance current control with long-term stewardship."
            )
        ]

    if title == "Where There's Livestock, There's Dead Stock":
        if "anthrax investigation" in text:
            return [
                q(
                    "What is a key precaution if anthrax is suspected in a livestock sudden-death case?",
                    ["Avoid opening the carcass before official advice", "Immediately perform a full necropsy in the field", "Assume clostridial disease until proven otherwise", "Move the carcass through the farmyard for inspection"], 0,
                    "Correct. Carcasses should not be opened if anthrax is suspected."
                ),
                q(
                    "Why is anthrax considered especially important from a public-health perspective?",
                    ["It is a serious zoonotic disease", "It affects only wildlife", "It is transmitted only by ticks", "It never requires official involvement"], 0,
                    "Correct. Anthrax is important because it is zoonotic and high consequence."
                )
            ]
        if "sudden death" in text or "clostridial disease" in text:
            return [
                q(
                    "Which feature is typical of many clostridial diseases of cattle and sheep?",
                    ["Peracute onset with rapid deterioration or sudden death", "Slow progression over many months in every case", "Primary conjunctivitis as the only sign", "Exclusive transmission through milk"], 0,
                    "Correct. Many clostridial diseases are peracute and may cause sudden death."
                ),
                q(
                    "Why should clostridial diseases be high on the differential list for sudden death in grazing livestock?",
                    ["They are important and often rapidly fatal causes of sudden death", "They never affect sheep", "They are always preceded by chronic diarrhoea", "They do not respond to prevention"], 0,
                    "Correct. Clostridial disease is an important cause of sudden death in livestock."
                )
            ]
        return [
            q(
                "Which preventive measure is central to controlling common clostridial diseases in livestock?",
                ["Appropriate vaccination", "Routine thoracic radiography", "Dental prophylaxis", "Avoiding pasture entirely"], 0,
                "Correct. Vaccination is central to prevention of many clostridial diseases."
            ),
            q(
                "Why is a logical differential list important in a livestock sudden-death case?",
                ["It guides appropriate investigation, biosecurity, and control measures", "It only matters after laboratory confirmation", "It replaces sample collection", "It is mainly for insurance wording"], 0,
                "Correct. Differentials guide investigation and immediate control decisions."
            )
        ]

    if title == "Endocrine System Pathology 1":
        if "basic ways in which endocrine disease" in text or "increased and decreased endocrine function" in text:
            return [
                q(
                    "Endocrine disease causes clinical signs mainly because hormones:",
                    ["Alter target-organ function when present in excess or deficiency", "Only affect the reproductive tract", "Act exclusively within the endocrine gland itself", "Never influence metabolism"], 0,
                    "Correct. Clinical signs reflect effects of hormone excess, deficiency, or target-organ response."
                ),
                q(
                    "Which mechanism can lead to decreased endocrine function?",
                    ["Loss or destruction of hormone-producing tissue", "Increased hormone-secreting tumour burden", "Enhanced receptor stimulation everywhere", "Excess delivery of precursor hormones"], 0,
                    "Correct. Endocrine hypofunction can result from loss of hormone-producing tissue."
                )
            ]
        if "hyperadrenocorticism" in text or "hypoadrenocorticism" in text:
            return [
                q(
                    "Pituitary-dependent hyperadrenocorticism results from excessive secretion of:",
                    ["ACTH", "TSH", "Insulin", "PTH"], 0,
                    "Correct. Pituitary-dependent HAC is driven by excess ACTH."
                ),
                q(
                    "Why is hypoadrenocorticism clinically serious?",
                    ["Deficiency of adrenal hormones can cause major fluid and electrolyte disturbance", "It only causes cosmetic skin changes", "It is always subclinical", "It increases cortisol production"], 0,
                    "Correct. Hypoadrenocorticism can cause life-threatening hormonal and electrolyte abnormalities."
                )
            ]
        if "pheochromocytomas" in text:
            return [
                q(
                    "Pheochromocytomas arise from which part of the adrenal gland?",
                    ["Adrenal medulla", "Zona glomerulosa", "Zona fasciculata", "Adrenal capsule"], 0,
                    "Correct. Pheochromocytomas arise from chromaffin cells of the adrenal medulla."
                ),
                q(
                    "Why can pheochromocytomas cause marked cardiovascular signs?",
                    ["They may secrete catecholamines", "They destroy pancreatic beta cells", "They directly block aldosterone receptors", "They cause severe hypothyroidism"], 0,
                    "Correct. Catecholamine secretion can produce major cardiovascular effects."
                )
            ]
        return [
            q(
                "Insulin-secreting beta-cell tumours most directly predispose to which biochemical abnormality?",
                ["Hypoglycaemia", "Hypernatraemia", "Hypercalcaemia", "Azotaemia"], 0,
                "Correct. Excess insulin from beta-cell tumours can cause hypoglycaemia."
            ),
            q(
                "Why is diabetes mellitus an endocrine disease of major clinical importance?",
                ["Disordered insulin function causes sustained metabolic disturbance", "It only affects the pancreas histologically without systemic effects", "It is always secondary to infection", "It does not alter glucose homeostasis"], 0,
                "Correct. Diabetes mellitus causes major systemic metabolic derangement."
            )
        ]

    if title == "How do you prepare animals for anaesthesia?":
        if "asa" in text or "classification of risk" in text:
            return [
                q(
                    "What is the main purpose of the ASA classification system before anaesthesia?",
                    ["To communicate pre-anaesthetic patient risk", "To choose the suture pattern", "To calculate fluid deficit exactly", "To predict recovery time to the minute"], 0,
                    "Correct. ASA status is used to communicate anaesthetic risk."
                ),
                q(
                    "A patient with severe systemic disease would be placed in which general ASA risk concept?",
                    ["A higher-risk category than a healthy patient", "The same category as a healthy patient", "A category based only on age", "A category based only on weight"], 0,
                    "Correct. Severe systemic disease increases ASA risk category."
                )
            ]
        if "fasting" in text:
            return [
                q(
                    "Why is pre-operative fasting used before anaesthesia?",
                    ["To reduce the risk of regurgitation or vomiting during anaesthesia", "To improve vaccine response", "To increase blood glucose in all species", "To eliminate the need for airway protection"], 0,
                    "Correct. Fasting helps reduce the risk of regurgitation and aspiration."
                ),
                q(
                    "Why must fasting plans be evidence-based and species-appropriate?",
                    ["Excessive or inappropriate fasting can itself be harmful", "All species should be fasted identically", "Fasting has no physiological effects", "Only rabbits benefit from fasting"], 0,
                    "Correct. Fasting should be tailored because inappropriate fasting can cause harm."
                )
            ]
        return [
            q(
                "What is a key part of a pre-anaesthetic assessment?",
                ["Identifying patient-specific risks and planning accordingly", "Skipping history if the procedure is short", "Choosing drugs before examining the patient", "Assuming all healthy animals have identical risk"], 0,
                "Correct. Assessment identifies risk and informs the anaesthetic plan."
            ),
            q(
                "Why are safety checklists useful before anaesthesia?",
                ["They reduce avoidable errors and improve team communication", "They replace monitoring", "They are only for referral hospitals", "They are needed only for emergency surgery"], 0,
                "Correct. Checklists reduce preventable errors and improve communication."
            )
        ]

    if title == "Professionalism: Health and Safety 1":
        if "riddor" in text or "coshh" in text:
            return [
                q(
                    "COSHH mainly relates to controlling risks from:",
                    ["Hazardous substances", "Orthopaedic implants", "Only ionising radiation", "Client complaints"], 0,
                    "Correct. COSHH concerns control of hazardous substances."
                ),
                q(
                    "RIDDOR is relevant because some workplace incidents must be:",
                    ["Formally reported", "Prescribed with antibiotics", "Recorded only in the patient's notes", "Ignored if minor"], 0,
                    "Correct. RIDDOR covers reportable workplace injuries and incidents."
                )
            ]
        if "cat bite" in text:
            return [
                q(
                    "Why should a cat bite to a person be taken seriously?",
                    ["It can introduce infection deeply through puncture wounds", "It is usually cleaner than a scratch", "It never requires medical advice", "It is only a problem in immunosuppressed cats"], 0,
                    "Correct. Cat bites can seed serious infection deeply."
                ),
                q(
                    "What advice is appropriate after a cat bite sustained at work?",
                    ["Clean the wound promptly and seek medical advice because infection risk is significant", "Seal it immediately with glue and ignore it", "Wait for swelling before washing", "Only report it if the cat is vaccinated"], 0,
                    "Correct. Prompt wound care and medical advice are appropriate after cat bites."
                )
            ]
        return [
            q(
                "Who has health and safety responsibilities in the veterinary workplace?",
                ["Both employers and employees", "Only the employer", "Only the most senior vet", "Only external inspectors"], 0,
                "Correct. Health and safety duties are shared between employer and employee."
            ),
            q(
                "Why is manual handling training important in veterinary practice?",
                ["It reduces injury risk to both people and animals", "It removes the need for risk assessment", "It applies only to lifting equipment", "It is unrelated to patient welfare"], 0,
                "Correct. Safe manual handling protects staff and patients."
            )
        ]

    if title == "Sutures and Suture Patterns":
        if "suture material" in text:
            return [
                q(
                    "Which suture material property most directly affects how quickly tensile strength is lost in tissue?",
                    ["Whether it is absorbable or non-absorbable", "Needle colour", "Whether the pack is square", "The surgeon's dominant hand"], 0,
                    "Correct. Absorbability affects how long tensile strength is retained."
                ),
                q(
                    "What is a common advantage of monofilament suture over multifilament suture?",
                    ["Lower tissue drag for bacteria and less capillarity", "Greater knot security in every context", "Faster absorption in all tissues", "It never slips"], 0,
                    "Correct. Monofilament sutures generally have lower capillarity and tissue drag."
                )
            ]
        if "needle types" in text:
            return [
                q(
                    "Which needle type is generally preferred for delicate soft tissue?",
                    ["Swaged atraumatic needle matched to the tissue", "Large cutting needle for all tissues", "Only reverse cutting regardless of tissue", "Blunt orthopaedic wire"], 0,
                    "Correct. Needle choice should match tissue type and minimise trauma."
                ),
                q(
                    "Why are cutting needles used for some tissues?",
                    ["They penetrate tougher tissues such as skin more effectively", "They are required for all hollow viscera", "They dissolve faster in tissue", "They prevent knot slippage"], 0,
                    "Correct. Cutting needles are often used for tougher tissues like skin."
                )
            ]
        return [
            q(
                "What is a major advantage of a simple interrupted pattern?",
                ["Failure of one knot does not cause the whole line to fail", "It is always faster than a continuous pattern", "It cannot strangulate tissue", "It is used only on skin"], 0,
                "Correct. Each interrupted suture is independent."
            ),
            q(
                "When might staples be useful for closure?",
                ["When rapid skin closure is desirable", "For vascular anastomosis in every case", "To replace deep fascial closure", "Only in contaminated bowel surgery"], 0,
                "Correct. Staples can be useful for rapid skin closure."
            )
        ]

    if title == "Local and Regional Anaesthesia":
        return [
            q(
                "How do local anaesthetics primarily prevent pain transmission?",
                ["By blocking voltage-gated sodium channels", "By stimulating opioid receptors only", "By increasing acetylcholine release", "By inhibiting vitamin K recycling"], 0,
                "Correct. Local anaesthetics block sodium channels and prevent impulse propagation."
            ),
            q(
                "Why are regional anaesthetic techniques clinically useful?",
                ["They improve analgesia and can reduce general anaesthetic requirements", "They eliminate the need for anatomy knowledge", "They are used only in referral centres", "They always replace systemic analgesia"], 0,
                "Correct. Regional techniques improve analgesia and reduce anaesthetic burden."
            )
        ]

    if title == "Diagnostic Cytology":
        return [
            q(
                "What is a major advantage of cytology over histopathology in many first-line cases?",
                ["It can provide rapid cellular information with minimal invasiveness", "It always gives better tissue architecture detail", "It replaces all biopsy techniques", "It requires no sample interpretation"], 0,
                "Correct. Cytology is quick and minimally invasive."
            ),
            q(
                "What is a key limitation of cytology compared with histopathology?",
                ["Architecture is less well assessed", "Cells cannot be stained", "It cannot identify inflammation", "It is never useful for masses"], 0,
                "Correct. Cytology gives less architectural context than histopathology."
            )
        ]

    if title == "Functional Neuroanatomy and the Neurological Examination":
        if "lesion localisation" in text or "spinal levels" in text:
            return [
                q(
                    "What is the purpose of lesion localisation in a neurological examination?",
                    ["To identify where in the nervous system dysfunction is occurring", "To determine the exact aetiology immediately", "To replace diagnostic testing", "To avoid cranial nerve assessment"], 0,
                    "Correct. Localisation identifies the neuroanatomical site of dysfunction."
                ),
                q(
                    "Why are postural reactions useful in the neurological exam?",
                    ["They help detect deficits in conscious proprioceptive pathways", "They measure liver function", "They directly confirm myasthenia gravis", "They replace gait assessment"], 0,
                    "Correct. Postural reactions help assess proprioceptive pathways."
                )
            ]
        return [
            q(
                "Why are cranial nerve responses valuable in a neurological examination?",
                ["They help localise lesions within the brainstem or peripheral cranial nerves", "They only matter in ophthalmology clinics", "They replace spinal reflexes", "They are irrelevant in obtunded patients"], 0,
                "Correct. Cranial nerve responses can be strongly localising."
            ),
            q(
                "What does the neurological examination attempt to connect directly to anatomy?",
                ["Observed deficits and likely neuroanatomical lesion sites", "Only the owner's concerns", "Only laboratory values", "Only treatment cost"], 0,
                "Correct. The exam links abnormal findings to neuroanatomical localisation."
            )
        ]

    if title == "Antibacterials 1: Key Principles and Beta lactam Drugs":
        return [
            q(
                "Beta-lactam antibacterials primarily act by interfering with:",
                ["Bacterial cell wall synthesis", "Bacterial DNA transcription via gyrase", "Fungal ergosterol synthesis", "Viral reverse transcriptase"], 0,
                "Correct. Beta-lactams interfere with bacterial cell wall synthesis."
            ),
            q(
                "Why are amoxicillin and clavulanic acid commonly combined?",
                ["Clavulanic acid inhibits some beta-lactamases and protects amoxicillin", "They must be given together to cross the blood-brain barrier", "Clavulanic acid is the main antibacterial and amoxicillin is inactive", "The combination eliminates all resistance"], 0,
                "Correct. Clavulanic acid inhibits some beta-lactamases and protects amoxicillin."
            )
        ]

    if title == "Equine Clinical Examination":
        return [
            q(
                "What is the value of a methodical clinical examination in the horse?",
                ["It improves detection and interpretation of abnormal findings", "It replaces history taking", "It is only useful in referral hospitals", "It should focus only on temperature"], 0,
                "Correct. A methodical examination improves detection and interpretation."
            ),
            q(
                "Which artery is commonly used for pulse assessment in the horse's head?",
                ["Facial artery", "Brachial artery", "Median artery", "Ulnar artery"], 0,
                "Correct. The facial artery is a common pulse site in the horse."
            )
        ]

    if title == "Travelling dogs and global diseases":
        return [
            q(
                "Why is travel history important in dogs with unusual clinical presentations?",
                ["It may introduce exposure to region-specific infectious diseases", "It only matters for microchip registration", "It replaces diagnostic testing", "Travel cannot affect differential diagnoses"], 0,
                "Correct. Travel history can substantially alter infectious differentials."
            ),
            q(
                "What is a major concern with imported vector-borne disease in dogs?",
                ["Pathogens not commonly encountered locally may be introduced", "They always resolve without treatment", "They are limited to gastrointestinal signs only", "They cannot affect public health or local epidemiology"], 0,
                "Correct. Imported dogs may carry region-specific vector-borne diseases."
            )
        ]

    if title == "Clinical and Professional Reasoning : Formulating Differential Diagnoses":
        return [
            q(
                "What makes a good differential diagnosis list?",
                ["It is prioritised by likelihood, severity, and fit with the evidence", "It includes every disease ever described alphabetically", "It contains only one diagnosis", "It avoids revision as new data appear"], 0,
                "Correct. Good differentials are prioritised and evidence-based."
            ),
            q(
                "Why should a differential list be revised as new findings emerge?",
                ["New information changes the relative probability of diagnoses", "Differentials should never change once written down", "Only laboratory tests can change a differential list", "Revision weakens clinical reasoning"], 0,
                "Correct. Clinical reasoning requires updating differentials as evidence changes."
            )
        ]

    if title == "Understanding Renal Pathology - Part A" or title == "Understanding Renal Pathology - Part B" or title == "Approach to Chronic Kidney Disease - Part A" or "hyperadrenocorticism in dog" in title.lower():
        return [
            q(
                "Which finding is commonly associated with chronic kidney disease?",
                ["Reduced renal concentrating ability", "Persistent hyperinsulinaemia only", "Obligate pleural effusion", "Generalised lymph node agenesis"], 0,
                "Correct. Impaired concentrating ability is common in chronic kidney disease."
            ),
            q(
                "Why is renal pathology clinically important to understand?",
                ["Different lesion patterns affect function, prognosis, and management", "Kidney lesions rarely affect physiology", "All renal disease is managed identically", "Histopathology has no relevance to case management"], 0,
                "Correct. Renal lesion type influences function, prognosis, and management."
            )
        ]

    if title == "Equine Breeding - Part A":
        return [
            q(
                "Why is knowledge of the mare's oestrous cycle important in breeding management?",
                ["It guides optimal timing of mating or insemination", "It only matters after foaling", "It replaces reproductive examination", "Cycle timing is identical in all species and seasons"], 0,
                "Correct. Cycle timing is central to breeding management."
            ),
            q(
                "Which reproductive management tool is commonly used to time breeding in mares?",
                ["Ultrasonographic monitoring of ovarian activity", "Thoracic radiography", "Schirmer tear testing", "Electrocardiography"], 0,
                "Correct. Ovarian ultrasonography is commonly used in mare breeding management."
            )
        ]

    if title == "Mental Wellbeing: Further tools to help yourself and others":
        return [
            q(
                "What is a practical reason to develop mental wellbeing tools in veterinary training?",
                ["They help recognise stress and support early coping or signposting", "They remove all workload pressures", "They replace professional supervision", "They are relevant only outside clinical training"], 0,
                "Correct. Wellbeing tools help recognise stress and support earlier intervention."
            ),
            q(
                "What is an appropriate response if you are concerned about a colleague's wellbeing?",
                ["Open a supportive conversation and signpost appropriate help", "Ignore it unless performance collapses", "Discuss it only with clients", "Assume it is a private issue with no professional relevance"], 0,
                "Correct. Supportive conversation and signposting are appropriate first steps."
            )
        ]

    if title == "Oncology 2: Surgical Treatment Options":
        return [
            q(
                "What is a major aim of oncologic surgical planning?",
                ["Achieve appropriate tumour control while preserving function where possible", "Remove tissue without regard to margins", "Avoid staging before surgery", "Use surgery only for benign lesions"], 0,
                "Correct. Surgical oncology balances tumour control with functional outcome."
            ),
            q(
                "Why are surgical margins important in tumour surgery?",
                ["They affect the likelihood of local disease control", "They only influence suture choice", "They are irrelevant once a mass is removed", "They matter only in skin closure"], 0,
                "Correct. Margin adequacy is central to local tumour control."
            )
        ]

    if title == "Review and Refresh: Urinary teaching" or "dysuria in dogs and cats" in title.lower():
        return [
            q(
                "Which differential is commonly prioritised in a dysuric cat?",
                ["Feline lower urinary tract disease", "Mitral valve dysplasia", "Guttural pouch mycosis", "Cranial cruciate rupture"], 0,
                "Correct. FLUTD is a key differential in dysuric cats."
            ),
            q(
                "Why is species comparison useful when evaluating dysuria in dogs and cats?",
                ["Important differentials and risk patterns differ between species", "The causes are identical in both species", "Only cats develop urinary obstruction", "Only dogs develop bacterial cystitis"], 0,
                "Correct. Dogs and cats differ in important urinary differentials and patterns."
            )
        ]

    if title == "Dentistry 3: SA Extractions and Surgical Treatment Options":
        return [
            q(
                "What is a key principle of tooth extraction in small animals?",
                ["Create adequate access and minimise trauma to surrounding tissues", "Remove the crown only and leave roots routinely", "Use maximal force without elevation", "Avoid radiography in all cases"], 0,
                "Correct. Good extraction technique requires access and atraumatic tissue handling."
            ),
            q(
                "Why is dental radiography useful before and after extraction?",
                ["It helps assess root anatomy and confirm complete removal", "It is only for counting incisors", "It prevents the need for analgesia", "It is unnecessary in multirooted teeth"], 0,
                "Correct. Dental radiographs help plan extraction and confirm root removal."
            )
        ]

    if title == "Dental diseases in rabbits and small herbivores":
        return [
            q(
                "Why are rabbits especially prone to dental disease?",
                ["Their teeth grow continuously throughout life", "They lack cheek teeth", "Their incisors have no pulp", "Dental disease occurs only after trauma"], 0,
                "Correct. Rabbits have continuously growing teeth and are prone to malocclusion and overgrowth."
            ),
            q(
                "What is a common consequence of cheek tooth disease in rabbits?",
                ["Oral pain with reduced appetite and secondary gastrointestinal problems", "Immediate polycythaemia", "Loss of all whiskers", "Patellar luxation"], 0,
                "Correct. Dental pain often reduces appetite and can lead to GI stasis."
            )
        ]

    if title == "Overview of the Musculoskeletal System 2":
        return [
            q(
                "Which cell type is primarily responsible for bone resorption?",
                ["Osteoclast", "Osteoblast", "Chondrocyte", "Fibroblast"], 0,
                "Correct. Osteoclasts are the main bone-resorbing cells."
            ),
            q(
                "What is the main role of osteoblasts in bone biology?",
                ["Produce osteoid and contribute to bone formation", "Resorb mineralised bone", "Form synovial fluid", "Generate skeletal muscle contraction"], 0,
                "Correct. Osteoblasts contribute to osteoid production and bone formation."
            )
        ]

    if title == "Basic Suturing Skills":
        return [
            q(
                "Why is a square knot preferred in basic suturing?",
                ["It provides a stable knot when tied correctly", "It is used only for bowel anastomosis", "It eliminates the need for tension control", "It cannot slip under any circumstances"], 0,
                "Correct. A correctly tied square knot is stable and appropriate for basic suturing."
            ),
            q(
                "What is a key safety point when handling surgical needles?",
                ["Use instruments where appropriate and avoid hand-to-hand passing of unprotected needles", "Always recap by hand after every bite", "Hold the needle at the tip with fingers during loading", "Leave used needles loose on the table"], 0,
                "Correct. Safe instrument handling reduces sharps injury risk."
            )
        ]

    if title == "General Pathology - cell and tissue responses 1":
        return [
            q(
                "Why can increased intracellular calcium contribute to cell injury?",
                ["It activates damaging enzymes and disrupts cellular homeostasis", "It prevents free radical generation completely", "It stabilises all cell membranes", "It directly increases glycogen stores"], 0,
                "Correct. Increased intracellular calcium can activate damaging enzymes."
            ),
            q(
                "Free radicals contribute to cellular damage mainly by causing:",
                ["Oxidative injury to lipids, proteins, and nucleic acids", "Improved ATP production", "Direct sterilisation of necrotic tissue", "Immediate calcification of healthy cells"], 0,
                "Correct. Free radicals cause oxidative damage to key cellular components."
            )
        ]

    if title == "Describe the manifestations of lymphoma and leukaemia in dogs and cats with consideration to other common differentials for these presentations":
        return [
            q(
                "Which finding is commonly associated with multicentric lymphoma in dogs?",
                ["Generalised peripheral lymphadenomegaly", "Patellar luxation", "Bilateral cataracts only", "Acute epistaxis from nasal foreign body"], 0,
                "Correct. Generalised lymphadenomegaly is a common presentation of multicentric lymphoma."
            ),
            q(
                "Why is a broad differential list still important when lymphoma or leukaemia is suspected?",
                ["Other diseases can also cause lymph node enlargement, cytopenias, or systemic illness", "These cancers have pathognomonic signs in all cases", "Cytology is never useful", "Leukaemia and lymphoma always present identically"], 0,
                "Correct. Several other diseases can mimic haematopoietic neoplasia."
            )
        ]

    if title == "Dentistry Step by Step case seminar":
        return [
            q(
                "What is the value of a stepwise approach in a dentistry case?",
                ["It helps combine history, examination, imaging, and treatment planning logically", "It replaces the oral examination", "It focuses only on cosmetic findings", "It removes the need for charting"], 0,
                "Correct. A stepwise approach helps structure diagnosis and treatment planning."
            ),
            q(
                "Which part of a dental case work-up often changes the final treatment plan most directly?",
                ["Detailed oral examination supported by dental radiography", "Body weight alone", "Coat colour", "Age without examination"], 0,
                "Correct. Oral examination and radiography strongly influence dental planning."
            )
        ]

    if title == "Professionalism: Health and Safety 2":
        if "hazard and risk" in text or "risk assessment" in text:
            return [
                q(
                    "What is the difference between a hazard and a risk?",
                    ["A hazard can cause harm, whereas risk reflects the likelihood and severity of that harm", "A risk causes harm and a hazard measures cost", "They mean exactly the same thing", "A hazard only applies to chemicals"], 0,
                    "Correct. Hazard is the source of harm; risk is the chance and consequence of harm."
                ),
                q(
                    "Why are risk assessments used in veterinary practice?",
                    ["To identify hazards and put suitable controls in place", "To avoid all clinical work", "To replace staff training", "To document incidents only after harm occurs"], 0,
                    "Correct. Risk assessment identifies hazards and supports suitable controls."
                )
            ]
        if "clinical samples" in text:
            return [
                q(
                    "Why must clinical samples be packaged and labelled correctly before sending to a laboratory?",
                    ["To protect handlers and preserve sample integrity", "Only to reduce postage cost", "Because sample identity is irrelevant once posted", "To avoid recording patient details"], 0,
                    "Correct. Safe and accurate packaging protects handlers and preserves sample integrity."
                ),
                q(
                    "What is a key consideration when transporting potentially hazardous samples?",
                    ["Appropriate containment and documentation", "Sending them loose within a box", "Avoiding labels that identify the sample", "Relying only on verbal notification"], 0,
                    "Correct. Hazardous samples require suitable containment and documentation."
                )
            ]
        return [
            q(
                "Why may pregnancy require additional consideration in a workplace risk assessment?",
                ["Some hazards affect susceptible persons differently", "Pregnancy removes all need for risk assessment", "Only manual handling matters", "Legal duties apply only after birth"], 0,
                "Correct. Susceptible persons may need additional protections in risk assessment."
            ),
            q(
                "What is the purpose of personal protective equipment in clinical work?",
                ["To reduce exposure to identified hazards", "To replace hygiene and procedural controls", "To remove all risk regardless of activity", "To identify senior staff"], 0,
                "Correct. PPE helps reduce exposure to hazards but does not replace other controls."
            )
        ]

    if title == "Anaesthesia and the Environment":
        return [
            q(
                "Why do some inhalational anaesthetics have a higher environmental impact than others?",
                ["They differ in global warming potential and atmospheric persistence", "Only oxygen flow determines environmental impact", "All volatile agents have identical environmental effects", "Environmental impact depends only on bottle colour"], 0,
                "Correct. Volatile agents differ markedly in global warming potential and persistence."
            ),
            q(
                "What is a practical way to reduce the carbon footprint of volatile anaesthesia when clinically appropriate?",
                ["Use lower fresh gas flows and minimise unnecessary waste", "Increase fresh gas flow in every case", "Leave vaporizers on between cases", "Replace monitoring with shorter anaesthetics"], 0,
                "Correct. Lower-flow techniques and waste reduction can reduce environmental impact."
            )
        ]

    if title == "Introduction to Poisoning":
        return [
            q(
                "What is an important first step when poisoning is suspected?",
                ["Use a structured approach to identify the likely toxin and stabilise the patient", "Induce emesis in every patient immediately", "Assume all poisonings are benign", "Wait for laboratory confirmation before treating shock"], 0,
                "Correct. Initial poisoning management requires structured assessment and stabilisation."
            ),
            q(
                "Why is identifying reputable poison information sources important?",
                ["Management decisions depend on accurate toxin-specific advice", "Any internet source is equally reliable", "Poisoning cases rarely need reference support", "Only laboratory staff need toxicology information"], 0,
                "Correct. Poisoning cases often require accurate toxin-specific guidance from reliable sources."
            )
        ]

    if title == "The Condemned Cow":
        return [
            q(
                "Why might postmortem findings and ante-mortem test results appear inconsistent in a bovine TB-related case?",
                ["Disease stage, lesion distribution, and test limitations can all affect what is detected", "All tests are perfectly sensitive and specific", "Postmortem examination is irrelevant once testing is done", "Only laboratory contamination can explain differences"], 0,
                "Correct. Test limitations and lesion distribution can create apparent inconsistencies."
            ),
            q(
                "What is a practical farm-level measure that can help reduce the risk of a TB breakdown?",
                ["Strengthen biosecurity and reduce contact with potential sources of infection", "Share equipment without cleaning to build herd immunity", "Avoid investigating reactor animals", "Stop all wildlife-proofing around feed stores"], 0,
                "Correct. Biosecurity measures can help reduce TB risk on farm."
            )
        ]

    if title == "Bovine clinical examination":
        return [
            q(
                "Why is a focused clinical examination often used in cattle practice?",
                ["Time, handling, and the presenting complaint may make a targeted exam more practical", "A full examination is never useful in cattle", "Focused exams replace all systematic thinking", "Only calves can be examined fully"], 0,
                "Correct. Practical constraints and the presenting complaint often shape bovine examination."
            ),
            q(
                "Which parameter is part of normal basic clinical assessment in a cow?",
                ["Temperature, pulse, and respiration", "Schirmer tear test only", "Dental charting", "ECG lead placement only"], 0,
                "Correct. Basic bovine clinical assessment includes temperature, pulse, and respiration."
            )
        ]

    if title == "Antibacterials 3 : Drugs Interfering with Metabolism and DNA":
        return [
            q(
                "Why do sulphonamides and trimethoprim show selective toxicity for bacteria?",
                ["They target bacterial folate synthesis pathways that differ from mammalian cells", "They act only on viral DNA", "They are inactive unless combined with insulin", "They bind mammalian ribosomes preferentially"], 0,
                "Correct. These drugs exploit differences in folate metabolism between bacteria and mammals."
            ),
            q(
                "Fluoroquinolones primarily affect bacteria by interfering with:",
                ["DNA replication and supercoiling", "Cell wall beta-lactam cross-linking", "Fungal sterol synthesis", "Neuromuscular transmission"], 0,
                "Correct. Fluoroquinolones interfere with bacterial DNA replication and supercoiling."
            )
        ]

    if title == "Lifecycles and epidemiology of key veterinary parasites":
        return [
            q(
                "Why is parasite life cycle knowledge important for control planning?",
                ["Interventions are most effective when they target key transmission stages", "Life cycles do not affect control choices", "Only adult parasites matter clinically", "Control is independent of host species"], 0,
                "Correct. Control measures depend heavily on life cycle and transmission stage."
            ),
            q(
                "What is a major epidemiological factor affecting parasite burdens on pasture?",
                ["Seasonal and environmental conditions that influence survival of infective stages", "Eye colour of the host", "Whether the animals are examined in the morning", "The brand of anthelmintic syringe"], 0,
                "Correct. Environmental and seasonal conditions strongly affect parasite epidemiology."
            )
        ]

    if title == "Anthelmintics 1":
        return [
            q(
                "What is a desirable property of an ideal anthelmintic?",
                ["Effective parasite control with good safety and practical administration", "High toxicity to the host", "A very narrow therapeutic index", "Activity only against non-pathogenic stages"], 0,
                "Correct. Ideal anthelmintics are effective, safe, and practical to use."
            ),
            q(
                "Why is classification of anthelmintic classes clinically useful?",
                ["Different classes vary in spectrum, mechanism, and resistance implications", "All anthelmintics work identically", "Classification only matters for packaging", "Mechanism is unrelated to resistance"], 0,
                "Correct. Class matters for spectrum, mechanism, and resistance stewardship."
            )
        ]

    if title == "First Principles of Skin Surgery":
        return [
            q(
                "Why is a tension-free skin closure important?",
                ["Excessive tension compromises perfusion and wound healing", "Tension improves blood supply", "It only affects cosmetic appearance", "Tension is irrelevant if antibiotics are used"], 0,
                "Correct. Excessive tension impairs perfusion and healing."
            ),
            q(
                "What is a major principle when planning a skin incision?",
                ["Place it to preserve blood supply and facilitate closure", "Ignore skin tension lines completely", "Make it longer than necessary by default", "Plan closure only after the incision is made"], 0,
                "Correct. Incision planning should consider blood supply and closure strategy."
            )
        ]

    if title == "How can you help with CPCR During Placements?":
        return [
            q(
                "Which finding most strongly suggests cardiopulmonary arrest in a small animal?",
                ["Unresponsiveness with absent effective breathing and no palpable pulse", "Mild tachycardia only", "Normal mentation with cyanosis", "Isolated vomiting"], 0,
                "Correct. CPCR is initiated when the patient is unresponsive with absent effective breathing and circulation."
            ),
            q(
                "Why is a post-CPCR debrief valuable?",
                ["It helps identify what went well, what can improve, and supports the team", "It is only for legal cases", "It replaces record keeping", "It should be avoided after unsuccessful resuscitation"], 0,
                "Correct. Debriefing supports learning, process improvement, and team wellbeing."
            )
        ]

    if title == "The Lucky Cat":
        if "owner of an emergency case" in text or "communication strategies" in text:
            return [
                q(
                    "When taking an emergency history, which information is especially important early?",
                    ["Timing, main problem, and immediate safety or stability concerns", "The patient's full vaccination history from birth only", "The owner's preferred payment method", "Detailed breed-line pedigree information"], 0,
                    "Correct. Early emergency history should focus on the presenting problem, timing, and immediate risks."
                ),
                q(
                    "Why is clear communication essential in an emergency case?",
                    ["It supports rapid prioritisation, consent, and coordinated care", "It is less important than in routine consults", "It only matters after the patient is stable", "It replaces triage"], 0,
                    "Correct. Clear communication supports triage, consent, and efficient emergency management."
                )
            ]
        if "triage" in text or "hypovolaemic shock" in text or "dehydration" in text:
            return [
                q(
                    "What is the main purpose of triage in emergency practice?",
                    ["Prioritise patients by urgency and immediate need", "Establish a final diagnosis before treatment", "Replace detailed examination", "Decide which cases can never be treated"], 0,
                    "Correct. Triage prioritises cases according to urgency and immediate need."
                ),
                q(
                    "Which finding is most consistent with hypovolaemic shock?",
                    ["Poor pulse quality with evidence of cardiovascular compromise", "Normal perfusion with mild thirst only", "Bilateral miosis with no circulatory change", "A stable patient with isolated skin scaling"], 0,
                    "Correct. Hypovolaemic shock causes clinically important circulatory compromise."
                )
            ]
        return [
            q(
                "What commonly differs between emergency management in small and large animal practice?",
                ["Handling constraints, environment, and available stabilisation options", "Basic physiology is irrelevant in large animals", "Only small animals require triage", "Large animal emergencies never need planning"], 0,
                "Correct. Handling, environment, and practical constraints often differ between small and large animal emergencies."
            ),
            q(
                "Why is a problem list useful in an emergency case?",
                ["It helps organise priorities for stabilisation and diagnostics", "It replaces the physical exam", "It is only for non-urgent referral cases", "It should not be updated once written"], 0,
                "Correct. A problem list helps structure emergency priorities."
            )
        ]

    if title == "Animal by-products":
        return [
            q(
                "Why are animal by-products legally categorised?",
                ["Different categories carry different public and animal health risks and disposal requirements", "Only to determine market price", "Because all by-products are handled identically", "To replace disease surveillance"], 0,
                "Correct. Categories reflect differing risk and legal disposal requirements."
            ),
            q(
                "What is the purpose of legally permitted disposal routes for animal by-products?",
                ["Reduce biosecurity and public-health risk associated with animal material", "Maximise transport distance", "Allow any disposal method chosen by the owner", "Avoid all record keeping"], 0,
                "Correct. Disposal routes are regulated to reduce animal and public health risk."
            )
        ]

    if title == "Meat Cuts":
        return [
            q(
                "Why is knowledge of meat cuts relevant to veterinary public health and meat inspection?",
                ["It links anatomy to product quality and inspection findings", "It only matters for retail pricing", "It is unrelated to carcass assessment", "It replaces lymph node examination"], 0,
                "Correct. Meat cuts relate anatomy to inspection and product quality."
            ),
            q(
                "Why can intramuscular injections affect meat quality?",
                ["They may cause local tissue damage and trimming losses", "They improve tenderness in all cases", "They only affect hide quality", "They have no effect once the animal is slaughtered"], 0,
                "Correct. Injection-site reactions can damage meat and reduce product value."
            )
        ]

    if title == "Antiprotozoals":
        return [
            q(
                "Why are some antiprotozoal drugs used mainly prophylactically?",
                ["They are often most effective at preventing heavy disease rather than reversing established severe damage", "They cannot affect protozoa at any stage", "They are only licensed for skin disease", "They replace hygiene and management completely"], 0,
                "Correct. Some antiprotozoals are used mainly to prevent disease expression."
            ),
            q(
                "What explains selective toxicity of many antiprotozoal drugs?",
                ["Protozoa differ sufficiently from host cells in target pathways or structures", "Protozoa are bacteria", "Host cells are unaffected by all drugs regardless of target", "Selective toxicity is unrelated to biochemistry"], 0,
                "Correct. Selective toxicity depends on exploitable biochemical differences."
            )
        ]

    if title == "Professionalism: Health and Safety 3":
        return [
            q(
                "Why is it important to know the responsible bodies for health and safety in the UK?",
                ["They define oversight, enforcement, and reporting expectations", "They only matter to building contractors", "They replace practice-level responsibility", "They are irrelevant to veterinary workplaces"], 0,
                "Correct. Responsible bodies define oversight and enforcement expectations."
            ),
            q(
                "Why should incidents be appraised from a health and safety perspective?",
                ["To identify preventable hazards and improve future control measures", "Only to assign blame", "Because incidents cannot reveal system problems", "Only if a regulator asks"], 0,
                "Correct. Incident review helps identify hazards and improve control measures."
            )
        ]

    if title == "Descriptive Pathology":
        return [
            q(
                "What is the value of objective descriptive pathology before naming a disease process?",
                ["It separates what is observed from interpretation and improves diagnostic reasoning", "It replaces diagnosis entirely", "It is only for histology and not gross pathology", "It prevents formulation of a morphologic diagnosis"], 0,
                "Correct. Objective description supports sound interpretation and diagnosis."
            ),
            q(
                "What is a morphologic diagnosis intended to summarise?",
                ["The lesion type, distribution, severity, and duration where possible", "Only the likely infectious agent", "Only the organ name", "The treatment plan"], 0,
                "Correct. Morphologic diagnosis summarises key pathological features of the lesion."
            )
        ]

    if title == "Oncology 1: Approach to Cancer Diagnosis - Part B":
        return [
            q(
                "Why is clinical staging important in oncology?",
                ["It helps assess disease extent and informs prognosis and treatment planning", "It replaces cytology and histopathology", "It is only relevant after surgery", "It matters only in horses"], 0,
                "Correct. Staging helps determine extent of disease and guides planning."
            ),
            q(
                "Why might a cancer case be referred?",
                ["Specialist diagnostics or treatment options may be required", "Referral is only for benign masses", "Referral is unrelated to prognosis or treatment complexity", "General practice can always provide identical options"], 0,
                "Correct. Referral may be indicated when specialist diagnostics or treatment are needed."
            )
        ]

    if title == "Oncology 3: Medical Treatment Options":
        return [
            q(
                "Why is multimodal chemotherapy used in some oncology cases?",
                ["Different drugs may target tumour biology in complementary ways", "Because all drugs have identical toxicity profiles", "To avoid monitoring side effects", "Because single-agent therapy is never useful"], 0,
                "Correct. Multimodal protocols may combine different mechanisms and treatment goals."
            ),
            q(
                "Why are chemotherapeutic safety precautions important in practice?",
                ["Cytotoxic drugs can pose risks to staff, patients, and owners", "They are only needed for large animal cases", "They replace dose calculations", "They are optional if gloves are worn"], 0,
                "Correct. Handling cytotoxic agents requires careful safety precautions."
            )
        ]

    if title == "Antibacterials 2 : Drugs Interfering with Protein Synthesis":
        return [
            q(
                "Why can antibacterial drugs target protein synthesis selectively?",
                ["Bacterial ribosomes differ sufficiently from mammalian ribosomes", "Bacteria do not make proteins", "Mammalian ribosomes are absent from host cells", "Protein synthesis is irrelevant to bacterial survival"], 0,
                "Correct. Selectivity depends on differences between bacterial and mammalian ribosomes."
            ),
            q(
                "Why is knowledge of adverse effects important when using protein-synthesis inhibitors?",
                ["Drug choice should balance likely benefit with patient-specific risks", "These drugs have no clinically important side effects", "Side effects only occur in people", "Adverse effects are unrelated to antibacterial class"], 0,
                "Correct. Clinical use requires balancing efficacy with safety."
            )
        ]

    if title == "Sheep: Infectious Disease of the Feet":
        return [
            q(
                "Why is footrot an important flock-level disease?",
                ["It is contagious and can cause substantial lameness and welfare loss", "It affects only individual sheep and never spreads", "It is purely cosmetic", "It cannot affect productivity"], 0,
                "Correct. Footrot is contagious and important for both welfare and productivity."
            ),
            q(
                "Why must outbreak management of infectious lameness focus on both treatment and control measures?",
                ["Because individual treatment alone may not stop flock transmission", "Because prevention is irrelevant once disease is present", "Because sheep never act as sources of infection", "Because pain relief is unnecessary if antibiotics are used"], 0,
                "Correct. Outbreak control requires flock-level measures as well as individual treatment."
            )
        ]

    if title == "Approach to common feline infectious diseases":
        if "upper respiratory tract" in text or "urt" in text:
            return [
                q(
                    "Which infectious agent is a common cause of feline upper respiratory tract disease?",
                    ["Feline herpesvirus-1", "Babesia canis", "Dictyocaulus viviparus", "Brucella abortus"], 0,
                    "Correct. Feline herpesvirus-1 is a common cause of feline URT disease."
                ),
                q(
                    "What is a common sign of feline upper respiratory tract infection?",
                    ["Sneezing with nasal or ocular discharge", "Generalised oedema", "Severe polyuria only", "Acute plantigrade stance"], 0,
                    "Correct. Sneezing with nasal or ocular discharge is a common URT sign."
                )
            ]
        if "retrovirus" in text or "felv" in text or "fiv" in text:
            return [
                q(
                    "Which retrovirus is commonly associated with immunosuppression and opportunistic disease in cats?",
                    ["FIV", "FHV-1", "Bordetella bronchiseptica", "Toxocara cati"], 0,
                    "Correct. FIV is associated with immunosuppression and secondary disease risk."
                ),
                q(
                    "Why is FeLV clinically important?",
                    ["It can be associated with immunosuppression, neoplasia, and other systemic disease", "It affects only the upper respiratory tract", "It is always self-limiting and clinically trivial", "It can only be diagnosed postmortem"], 0,
                    "Correct. FeLV is important because of its association with major systemic disease."
                )
            ]
        return [
            q(
                "Why is vaccination relevant in common feline infectious disease control?",
                ["It can reduce risk of important preventable infectious disease", "It removes the need for isolation or hygiene", "It is irrelevant in multi-cat households", "It only affects parasite control"], 0,
                "Correct. Vaccination is part of prevention for important feline infectious diseases."
            ),
            q(
                "Why are diagnostic tests useful in feline infectious disease work-ups?",
                ["They help distinguish between clinically similar infectious and non-infectious differentials", "They replace history taking", "They are only useful after treatment", "They are unnecessary if the cat is pyrexic"], 0,
                "Correct. Diagnostic testing helps distinguish between similar differentials."
            )
        ]

    if title == "Hygiene of Eggs":
        return [
            q(
                "Why is Salmonella control especially important in egg production systems?",
                ["Egg-associated contamination has major public health significance", "It only affects shell colour", "It is irrelevant once birds are vaccinated", "It matters only in broiler flocks"], 0,
                "Correct. Salmonella control in laying birds is important because of public health risk."
            ),
            q(
                "What is a major reason for strict biosecurity on egg farms?",
                ["To reduce introduction and spread of important pathogens such as Salmonella", "To improve egg size only", "To replace monitoring programmes", "To avoid all vaccination"], 0,
                "Correct. Biosecurity helps reduce introduction and spread of important pathogens."
            )
        ]

    if title == "Ectoparasiticides":
        return [
            q(
                "Why is mechanism of action important when choosing an ectoparasiticide?",
                ["Different drugs target parasites differently and have different safety profiles", "All ectoparasiticides work identically", "Mechanism is unrelated to adverse effects", "Choice depends only on pack size"], 0,
                "Correct. Drug choice depends on target spectrum, mechanism, and safety."
            ),
            q(
                "Why must adverse effects be considered when selecting ectoparasiticides?",
                ["Species, age, and clinical context affect drug safety", "Adverse effects occur only with overdoses in people", "They are irrelevant if parasites are visible", "Topical products have no safety considerations"], 0,
                "Correct. Safety depends on species, patient factors, and drug choice."
            )
        ]

    if title == "Anthelmintics 2":
        return [
            q(
                "Why does anthelmintic resistance become more likely with repeated blanket treatment?",
                ["Selection pressure favours survival of resistant parasites", "It removes all parasite genetics from the population", "It prevents refugia from being lost", "Resistance develops only from underfeeding"], 0,
                "Correct. Repeated broad treatment increases selection pressure for resistance."
            ),
            q(
                "Why might combination anthelmintic products be used in resistance management?",
                ["They may broaden spectrum and can improve efficacy in some contexts", "They eliminate all need for diagnostics", "They guarantee no resistance will develop", "They are always safer than single-agent products"], 0,
                "Correct. Combination products may broaden control and improve efficacy in some settings."
            )
        ]

    if title == "Sustainable Control of Small Animal Endo- and Ectoparasites Case Seminar":
        return [
            q(
                "Why should sustainable parasite control plans be tailored to the individual pet?",
                ["Exposure risk varies with lifestyle, travel, and environment", "All dogs and cats need the same parasite plan", "Only body weight matters", "Season has no effect on parasite risk"], 0,
                "Correct. Sustainable parasite control depends on individual exposure risk."
            ),
            q(
                "Why are diagnostics useful in sustainable parasite control?",
                ["They can support more targeted treatment decisions", "They replace clinical history", "They are unnecessary in travel cases", "They make resistance irrelevant"], 0,
                "Correct. Diagnostics can support more targeted and sustainable treatment choices."
            )
        ]

    if title == "Scientific Assessment of Welfare 1":
        return [
            q(
                "Why is scientific assessment of animal welfare needed?",
                ["Welfare should be assessed using evidence rather than assumption alone", "Welfare cannot be assessed objectively at all", "Only production measures matter", "It is relevant only to companion animals"], 0,
                "Correct. Scientific welfare assessment relies on evidence-based evaluation."
            ),
            q(
                "What is a key idea behind motivation and preference testing in welfare science?",
                ["The effort an animal will make can indicate the value it places on a resource", "Preference tests replace all other welfare measures", "Animals always choose what is best for long-term health", "Motivation is unrelated to welfare"], 0,
                "Correct. Motivation and preference tests can indicate the importance of a resource to the animal."
            )
        ]

    if title == "Reproduction in SA Practice - Part A":
        return [
            q(
                "Why is understanding normal reproductive endocrinology important in small animal practice?",
                ["It underpins timing of mating, fertility assessment, and reproductive management", "It only matters for herd health", "It is unrelated to breeding management", "It replaces vaginal cytology and progesterone testing"], 0,
                "Correct. Reproductive endocrinology underpins timing and fertility management."
            ),
            q(
                "What is the purpose of determining optimal mating time in the bitch or queen?",
                ["To increase the chance of successful conception", "To reduce vaccine reactions", "To prevent all pseudopregnancy", "To eliminate the need for breeding records"], 0,
                "Correct. Correct timing improves the chance of conception."
            )
        ]

    if title == "Digital Professionalism and GDPR":
        return [
            q(
                "Why is confidentiality of patient records important for students on placements as well as qualified vets?",
                ["Professional and legal duties apply to anyone handling patient information", "Students are exempt from confidentiality duties", "Confidentiality only matters after graduation", "It applies only to paper records"], 0,
                "Correct. Anyone handling patient information has professional and legal confidentiality responsibilities."
            ),
            q(
                "What is a key principle of digital professionalism?",
                ["Manage digital information in a way that protects confidentiality and professional reputation", "Share clinical material freely if names are removed informally", "Treat social media as separate from professional conduct", "Assume deleted posts cannot cause problems"], 0,
                "Correct. Digital professionalism includes protecting confidentiality and reputation."
            )
        ]

    if title == "Feedback in the Clinical Environment":
        return [
            q(
                "Why is feedback often challenging in the clinical environment?",
                ["Time pressure, hierarchy, and case urgency can affect how feedback is given and received", "Feedback is easy in all clinical situations", "Only students find feedback difficult", "Clinical work eliminates the need for structured feedback"], 0,
                "Correct. Clinical settings can make feedback challenging because of time and hierarchy."
            ),
            q(
                "What is a useful strategy when seeking feedback in practice?",
                ["Ask for specific, actionable feedback linked to a task or case", "Wait passively and hope feedback appears", "Ask only after major errors", "Avoid feedback during placements"], 0,
                "Correct. Specific, actionable feedback is most useful for development."
            )
        ]

    if title == "Bovine Reproduction 7. Herd Fertility":
        return [
            q(
                "Why is herd fertility work important in cattle practice?",
                ["Fertility strongly affects herd productivity, profitability, and health planning", "It matters only in beef systems", "It is unrelated to records and management", "It only concerns individual ovarian disease"], 0,
                "Correct. Herd fertility has major implications for productivity and management."
            ),
            q(
                "Why are fertility records valuable in herd investigation?",
                ["They help identify patterns, performance problems, and targets for intervention", "They replace examination of the cows", "They are only useful after a pregnancy diagnosis campaign", "They are irrelevant if calving is seasonal"], 0,
                "Correct. Fertility records help identify patterns and guide herd-level intervention."
            )
        ]

    if title == "Small Animal Reproduction Case Seminar":
        return [
            q(
                "Why is case-based reproductive reasoning useful in small animal practice?",
                ["It helps apply normal reproductive physiology to real clinical fertility or breeding problems", "It replaces all reproductive examination", "It only matters in farm animal work", "It is unrelated to case management"], 0,
                "Correct. Case-based reproductive reasoning applies physiology to clinical fertility problems."
            ),
            q(
                "What commonly guides decision-making in a small animal reproduction case?",
                ["History, cycle timing, examination findings, and breeding goals", "Coat colour alone", "Thoracic auscultation findings only", "Only the owner's first impression"], 0,
                "Correct. Reproductive case management depends on timing, history, findings, and goals."
            )
        ]

    if title == "Bovine Udder Health 2" or title == "Bovine Udder Health 3":
        return [
            q(
                "Why is udder health a major herd-level issue in dairy cattle?",
                ["It affects welfare, milk quality, and production performance", "It only affects cosmetic appearance of the udder", "It is unrelated to antimicrobial use", "It matters only at drying off"], 0,
                "Correct. Udder health has major implications for welfare, milk quality, and production."
            ),
            q(
                "Why are prevention and herd-level management important in mastitis control?",
                ["Because treatment of individual cows alone does not address herd risk factors", "Because mastitis is never infectious", "Because udder hygiene has no role", "Because only dry cows are affected"], 0,
                "Correct. Mastitis control requires management of herd-level risk factors as well as individual cases."
            )
        ]

    if title == "Describe cost pricing for services or goods and how this relates to value pricing and competitor pricing":
        return [
            q(
                "What is the difference between cost pricing and value pricing?",
                ["Cost pricing is based mainly on costs, whereas value pricing also considers perceived customer value", "They are identical terms", "Value pricing ignores the market completely", "Cost pricing is based only on competitor prices"], 0,
                "Correct. Cost pricing focuses on costs; value pricing also considers perceived value."
            ),
            q(
                "Why might competitor pricing still matter even when using value pricing?",
                ["The market context influences what customers will reasonably accept", "Competitor pricing should never be considered", "Competitor pricing replaces knowledge of your own costs", "It only matters in retail shops"], 0,
                "Correct. Market context still matters even when pricing is value-based."
            )
        ]

    if title == "SA Endocrine and Splenic Surgery":
        return [
            q(
                "Why is endocrine surgery often high-risk or high-consequence compared with routine soft tissue surgery?",
                ["Hormonal effects and local anatomy can create major peri-operative challenges", "Endocrine organs are always superficial and simple to remove", "It never requires imaging or planning", "Splenic surgery is unrelated to haemorrhage risk"], 0,
                "Correct. Endocrine surgery can be challenging because of hormone effects and anatomy."
            ),
            q(
                "Why does splenic surgery require careful peri-operative planning?",
                ["Splenic disease and surgery may involve major haemorrhage and systemic compromise", "The spleen has no important vascular supply", "Splenic lesions are always benign", "Splenectomy never changes postoperative monitoring needs"], 0,
                "Correct. Splenic surgery may involve major bleeding risk and systemic compromise."
            )
        ]

    if title == "Cardiology 1: Myocardial hypertrophy and congenital cardiac disease pathology":
        return [
            q(
                "What does myocardial hypertrophy represent pathologically?",
                ["An increase in myocardial mass in response to workload or disease", "Replacement of myocardium by cartilage", "A congenital valve defect only", "Acute pleural inflammation"], 0,
                "Correct. Myocardial hypertrophy is increased myocardial mass in response to increased demand or disease."
            ),
            q(
                "Why is congenital cardiac disease clinically important to distinguish from acquired disease?",
                ["Timing of onset, pathophysiology, and expected lesion types differ", "Both categories are pathologically identical", "Congenital disease cannot affect haemodynamics", "Only acquired disease produces murmurs"], 0,
                "Correct. Congenital and acquired cardiac diseases differ in onset, lesion type, and pathophysiology."
            )
        ]

    if title == "Cardiology 4: Treatment of Heart Disease":
        return [
            q(
                "Why are diuretics commonly used in heart failure?",
                ["They reduce fluid overload and congestion", "They directly repair valve lesions", "They eliminate all arrhythmias", "They increase preload to improve pulmonary oedema"], 0,
                "Correct. Diuretics are used mainly to reduce fluid overload and congestion."
            ),
            q(
                "Why may more than one cardiac drug class be used in a heart disease case?",
                ["Different drugs target different components of the pathophysiology", "All drugs have the same mechanism", "Combination therapy is used only to reduce cost", "Heart disease treatment is unrelated to underlying lesion type"], 0,
                "Correct. Different drug classes address different pathological mechanisms."
            )
        ]

    if title == "Respiratory system pathology 1":
        return [
            q(
                "Why does failure of respiratory defence mechanisms predispose to disease?",
                ["Pathogens and inhaled material are cleared less effectively", "It improves mucociliary clearance", "It prevents airway inflammation", "It only affects the pleura"], 0,
                "Correct. Failure of respiratory defences reduces clearance of pathogens and debris."
            ),
            q(
                "Which lesion distribution is classically associated with bronchopneumonia?",
                ["Cranioventral distribution", "Diffuse renal cortical distribution", "Caudodorsal pleural-only distribution", "A lesion confined to the myocardium"], 0,
                "Correct. Bronchopneumonia classically has a cranioventral distribution."
            )
        ]

    if title == "Equine Dentistry 1" or title == "Equine Dentistry 2":
        return [
            q(
                "Why is regular oral examination important in the horse?",
                ["Dental abnormalities can affect mastication, comfort, and performance", "Equine teeth rarely develop clinically relevant pathology", "Examination is only useful in foals", "It replaces knowledge of head anatomy"], 0,
                "Correct. Equine dental disease can affect comfort, chewing, and performance."
            ),
            q(
                "Why is detailed knowledge of equine dental anatomy useful clinically?",
                ["It guides examination, pathology recognition, and treatment planning", "It is only needed for tooth eruption charts", "It is unrelated to dental disease", "It replaces sedation and analgesia planning"], 0,
                "Correct. Dental anatomy underpins equine dental assessment and treatment planning."
            )
        ]

    if title == "SA Respiratory Medicine 3: How to Approach the Dyspnoeic Patient - Part B":
        return [
            q(
                "Why should a dyspnoeic patient be approached in a structured and low-stress way?",
                ["Stress can worsen respiratory compromise and destabilise the patient", "Respiratory cases should be restrained firmly before triage", "Only cardiac cases require triage", "Handling has no effect on respiratory effort"], 0,
                "Correct. Low-stress handling is important because stress can rapidly worsen dyspnoea."
            ),
            q(
                "What is a major value of lesion localisation in a dyspnoeic small animal?",
                ["It helps separate upper airway, lower airway, pleural, and parenchymal causes", "It removes the need for imaging", "It identifies the pathogen immediately", "It is only relevant after treatment"], 0,
                "Correct. Localising the problem helps narrow respiratory differentials."
            )
        ]

    if title == "Help! It's a Behaviour Case (Equine)":
        return [
            q(
                "Why is history especially important in an equine behaviour case?",
                ["Behaviour problems are strongly influenced by context, handling, and management", "Behaviour can be diagnosed from signalment alone", "Only physical examination matters", "Behaviour is unrelated to pain or environment"], 0,
                "Correct. Behaviour cases require careful history of context, management, and handling."
            ),
            q(
                "What should be considered early in any equine behaviour case?",
                ["Pain or physical disease as a contributor to the behaviour", "Only dominance hierarchy", "Immediate aversive training", "That all unwanted behaviour is purely learned"], 0,
                "Correct. Pain and medical disease should be considered early in behaviour work-ups."
            )
        ]

    if title == "Bovine Reproduction 1. Bovine Fertility Introduction and Examination":
        return [
            q(
                "Why is timing relative to the oestrous cycle important in bovine fertility work?",
                ["Reproductive findings and breeding decisions depend on cycle stage", "Cycle stage does not affect examination findings", "Only pregnancy diagnosis matters", "The cycle is irrelevant once the cow has calved"], 0,
                "Correct. Cycle stage influences findings and breeding decisions."
            ),
            q(
                "What is a major aim of a reproductive examination in the cow?",
                ["Assess the reproductive tract and identify causes of reduced fertility", "Measure thoracic compliance", "Replace herd records", "Determine parasite burdens"], 0,
                "Correct. Bovine reproductive examination aims to identify causes of subfertility or infertility."
            )
        ]

    if title == "Farm animal welfare assessment case seminar":
        return [
            q(
                "What is the purpose of welfare assessment in farm animals?",
                ["To evaluate animal-based and resource-based indicators of wellbeing", "To measure production only", "To replace clinical examination entirely", "To grade carcass value alone"], 0,
                "Correct. Welfare assessment uses indicators that reflect wellbeing and husbandry."
            ),
            q(
                "Why are animal-based measures valuable in welfare assessment?",
                ["They reflect how the animals are actually coping with their environment", "They are less useful than all resource-based measures", "They only apply after transport", "They are unrelated to health status"], 0,
                "Correct. Animal-based measures show the actual outcome of the animal's environment and management."
            )
        ]

    if title == "Endocrine 3: Canine Hypoadrenocorticism":
        return [
            q(
                "Why is canine hypoadrenocorticism often associated with electrolyte abnormalities?",
                ["Mineralocorticoid deficiency disrupts sodium and potassium balance", "It causes excess aldosterone", "Electrolytes are unaffected in endocrine disease", "Only glucose regulation is altered"], 0,
                "Correct. Mineralocorticoid deficiency causes important sodium and potassium disturbances."
            ),
            q(
                "Which presentation can raise suspicion of canine hypoadrenocorticism?",
                ["A vague waxing and waning gastrointestinal illness with weakness", "Sudden lameness after exercise only", "Persistent nasal discharge with stertor", "Generalised alopecia without systemic signs"], 0,
                "Correct. Hypoadrenocorticism often presents with vague but significant systemic illness."
            )
        ]

    if title == "Equine Breeding - Part B":
        return [
            q(
                "Why is uterine and ovarian assessment useful in equine breeding management?",
                ["It helps time breeding and identify reproductive pathology", "It replaces all breeding records", "It is only useful after abortion", "It cannot influence fertility planning"], 0,
                "Correct. Ovarian and uterine assessment guide timing and identify pathology."
            ),
            q(
                "What is a common reason to monitor follicular development in a mare?",
                ["To optimise timing of mating or insemination", "To detect laminitis risk", "To assess thoracic drainage", "To monitor hoof growth"], 0,
                "Correct. Follicular monitoring is used to optimise breeding timing."
            )
        ]

    if title == "Professionalism: Equality, Diversity and Inclusion and the Veterinary Team":
        return [
            q(
                "Why is equality, diversity, and inclusion important in the veterinary team?",
                ["It affects team culture, fairness, and the ability to work well together", "It is only relevant to recruitment paperwork", "It has no effect on team functioning", "It replaces professional standards"], 0,
                "Correct. EDI influences team function, fairness, and professional culture."
            ),
            q(
                "What is a practical effect of inclusive team behaviour?",
                ["People are more likely to contribute, raise concerns, and work effectively", "It prevents all disagreement", "It removes the need for leadership", "It is unrelated to patient care"], 0,
                "Correct. Inclusive teams support contribution, challenge, and effective collaboration."
            )
        ]

    if title == "Approach to Acute Kidney Injury":
        return [
            q(
                "What distinguishes acute kidney injury from chronic kidney disease clinically?",
                ["AKI develops over a short time course and may present with abrupt decline in renal function", "AKI always has small irregular kidneys", "AKI is always non-azotaemic", "Chronic kidney disease always resolves completely"], 0,
                "Correct. AKI is characterised by abrupt deterioration in renal function."
            ),
            q(
                "Why is early recognition of acute kidney injury important?",
                ["Prompt intervention may limit progression and complications", "AKI never affects prognosis", "It only matters after oliguria develops", "Fluid therapy is contraindicated in all cases"], 0,
                "Correct. Early recognition can improve management and outcome."
            )
        ]

    if title == "Urinary Diseases of Farm Animals":
        return [
            q(
                "Why can urinary tract disease in farm animals be difficult to detect early?",
                ["Signs may be subtle until disease is advanced", "All farm urinary disease causes dramatic haematuria immediately", "Urinary disease never affects production", "It can be diagnosed without examination"], 0,
                "Correct. Signs may be subtle, delaying recognition in farm animals."
            ),
            q(
                "What is an important consequence of obstructive urinary disease in male small ruminants?",
                ["Rapid deterioration due to post-renal compromise", "Primary corneal ulceration", "Immediate laryngeal paralysis", "Generalised lymph node necrosis"], 0,
                "Correct. Obstructive urinary disease can deteriorate rapidly and become life-threatening."
            )
        ]

    if title == "Cardiology 2: Acquired Cardiac Disease Pathology 1":
        return [
            q(
                "What does acquired cardiac disease mean in contrast to congenital disease?",
                ["The pathology develops after birth rather than being present at birth", "It only occurs in geriatric animals", "It affects only the myocardium", "It cannot involve valves"], 0,
                "Correct. Acquired disease develops after birth."
            ),
            q(
                "Why is pathology important when interpreting acquired cardiac disease?",
                ["Different lesions produce different haemodynamic consequences and clinical signs", "All acquired heart diseases are managed identically", "Pathology is irrelevant once a murmur is heard", "Only rhythm matters"], 0,
                "Correct. Pathology underpins the haemodynamic and clinical consequences."
            )
        ]

    if title == "Planning your career and preparing applications":
        return [
            q(
                "What improves the quality of a veterinary job application most directly?",
                ["Tailoring the application to the role with clear relevant evidence", "Using the same generic letter for every role", "Listing modules without relating them to the post", "Avoiding reflection on experience"], 0,
                "Correct. Strong applications are tailored and evidence-based."
            ),
            q(
                "Why is reflection useful when preparing applications?",
                ["It helps explain what was learned from experience and why it is relevant", "It replaces all practical experience", "It should be avoided in interviews", "It is only useful for academic posts"], 0,
                "Correct. Reflection helps communicate learning and relevance."
            )
        ]

    if title == "Cardiology 7: Antiarrhythmic Therapy - Part A" or title == "Cardiology 7: Antiarrhythmic Therapy - Part B":
        return [
            q(
                "What is a major reason antiarrhythmic therapy must be chosen carefully?",
                ["Antiarrhythmic drugs can themselves alter conduction and provoke adverse effects", "All arrhythmias respond to the same drug", "Drug choice is unrelated to the rhythm diagnosis", "They are used only in congenital disease"], 0,
                "Correct. Antiarrhythmics must be selected carefully because they affect conduction and can have important adverse effects."
            ),
            q(
                "Why is accurate rhythm diagnosis important before starting antiarrhythmic therapy?",
                ["Different arrhythmias require different management approaches", "Any tachyarrhythmia is treated identically", "Only heart rate matters", "ECG interpretation is unnecessary once a murmur is present"], 0,
                "Correct. Antiarrhythmic choice depends on the specific rhythm disturbance."
            )
        ]

    if title == "Dentistry 5: Feline Dentistry":
        return [
            q(
                "Which dental disease is especially important in cats?",
                ["Tooth resorption", "Equine odontoclastic tooth resorption only", "Laminitis", "Patellar luxation"], 0,
                "Correct. Tooth resorption is a major feline dental disease."
            ),
            q(
                "Why is full-mouth dental radiography especially valuable in cats?",
                ["Important feline dental pathology may be hidden below the gum line", "Cats rarely have root pathology", "It replaces oral examination", "It is only used for kittens"], 0,
                "Correct. Dental radiography is very important in cats because significant pathology may be subgingival."
            )
        ]

    if title == "Dentistry 2":
        return [
            q(
                "Why is charting important during a dental procedure?",
                ["It creates a structured record of findings and treatment", "It replaces radiography", "It is only needed for referral cases", "It has no clinical value once the procedure is finished"], 0,
                "Correct. Dental charting provides a structured clinical record."
            ),
            q(
                "What is a major benefit of a systematic oral examination?",
                ["It reduces the chance of missing clinically important pathology", "It makes radiography unnecessary", "It only helps with cosmetic findings", "It is relevant only in dogs"], 0,
                "Correct. A systematic examination reduces missed pathology."
            )
        ]

    if title == "The Dyspnoeic Cat":
        return [
            q(
                "What is a key first priority in a dyspnoeic cat?",
                ["Minimise stress while providing oxygen and rapid assessment", "Immediate full restraint for diagnostics", "Force oral examination before stabilisation", "Delay triage until history is complete"], 0,
                "Correct. Dyspnoeic cats should be handled gently and stabilised with minimal stress."
            ),
            q(
                "Why is minimal handling important in a dyspnoeic cat?",
                ["Stress can worsen respiratory compromise quickly", "It prevents all diagnostic planning", "Cats do not need auscultation", "Handling only affects cardiac cases"], 0,
                "Correct. Stress can significantly worsen respiratory distress in cats."
            )
        ]

    if title == "Pharmacology of Injectable and Inhalational Anaesthetics 1":
        return [
            q(
                "Why does drug mechanism matter when choosing an injectable anaesthetic agent?",
                ["Different agents produce different physiological effects and risks", "All injectable anaesthetics behave identically", "Mechanism is only relevant in laboratory species", "Choice depends only on bottle size"], 0,
                "Correct. Anaesthetic agents differ in mechanism, effects, and risks."
            ),
            q(
                "What is a key property of many inhalational anaesthetics in clinical use?",
                ["They allow depth of anaesthesia to be adjusted relatively quickly", "They provide complete analgesia alone", "They are eliminated only by the kidneys", "They never affect cardiovascular function"], 0,
                "Correct. Inhalational anaesthetics allow relatively adjustable depth."
            )
        ]

    if title == "Introduction to Wound Management":
        return [
            q(
                "What is an early priority when assessing a wound?",
                ["Determine its extent, contamination, and tissue viability", "Close it immediately without assessment", "Assume all wounds should be bandaged only", "Ignore deeper structures until discharge"], 0,
                "Correct. Early wound assessment must include extent, contamination, and viability."
            ),
            q(
                "Why is debridement important in wound management?",
                ["Devitalised tissue impairs healing and supports infection", "Debridement is cosmetic only", "Healthy tissue should always be removed widely", "It replaces lavage"], 0,
                "Correct. Debridement removes devitalised tissue that impairs healing."
            )
        ]

    if title == "How do you Monitor General Anaesthesia? Part A" or title == "How do you monitor general anaesthesia? Part B":
        return [
            q(
                "Why is anaesthetic monitoring important?",
                ["It helps detect developing problems before they become severe", "It only documents the case after recovery", "Monitoring is optional in short procedures", "It replaces pre-anaesthetic assessment"], 0,
                "Correct. Monitoring helps detect physiological compromise early."
            ),
            q(
                "What is the value of an anaesthetic record?",
                ["It provides a structured record of trends, interventions, and events", "It is only for legal disputes", "It replaces direct patient observation", "It is unnecessary if digital monitors are present"], 0,
                "Correct. The anaesthetic record tracks trends and interventions."
            )
        ]

    if title == "Farm Animal Sedation and Local Anaesthesia":
        return [
            q(
                "Why are local and regional techniques valuable in farm animal procedures?",
                ["They can provide effective analgesia without full general anaesthesia", "They are only used with inhalational anaesthesia", "They eliminate all restraint requirements", "They are irrelevant in standing surgery"], 0,
                "Correct. Local and regional analgesia are very useful in many standing farm animal procedures."
            ),
            q(
                "What must be considered when sedating farm animals for procedures?",
                ["Species, temperament, handling environment, and intended procedure", "Only the colour of the crush", "That all ruminants respond identically", "That local anaesthesia removes all risk"], 0,
                "Correct. Sedation planning depends on species, handling, environment, and procedure."
            )
        ]

    if title == "Further Clinical Skills 2":
        return [
            q(
                "What is the value of repeated clinical skills practice using models or simulations?",
                ["It improves technique, safety, and confidence before live-animal use", "It replaces supervised clinical training entirely", "It is only useful for written exams", "It prevents all need for feedback"], 0,
                "Correct. Repeated practice helps build safer and more reliable technique."
            ),
            q(
                "Why is feedback important during procedural skills training?",
                ["It helps correct errors before they become established habits", "It is only relevant after qualification", "It replaces all self-reflection", "It is unnecessary if the task is completed quickly"], 0,
                "Correct. Feedback helps improve technique and prevent poor habits."
            )
        ]
        if "sacroiliac joint" in text:
            return [
                q(
                    "What is the main function of the sacroiliac joint?",
                    ["Transmit propulsive forces from the hindlimb to the axial skeleton", "Allow wide circumduction like the hip", "Act as a hinge for digital flexion", "Generate synovial fluid for the stifle"], 0,
                    "Correct. The sacroiliac joint is important for force transmission and pelvic stability."
                ),
                q(
                    "The sacroiliac joint is formed between the sacrum and which part of the os coxae?",
                    ["Ilium", "Ischium", "Pubis", "Acetabulum only"], 0,
                    "Correct. The ilium articulates with the sacrum at the sacroiliac joint."
                )
            ]
        if "hip joint" in text:
            return [
                q(
                    "What type of synovial joint is the hip?",
                    ["Ball-and-socket joint", "Hinge joint", "Pivot joint", "Plane joint"], 0,
                    "Correct. The hip is a ball-and-socket synovial joint."
                ),
                q(
                    "Which structure deepens the acetabulum and improves hip stability?",
                    ["Acetabular labrum", "Medial meniscus", "Patellar ligament", "Dorsal annulus fibrosus"], 0,
                    "Correct. The acetabular labrum deepens the socket and improves stability."
                )
            ]
        if "stifle joint" in text and "movements" not in text and "cruciate" not in text and "patellar ligament" not in text:
            return [
                q(
                    "Which bones form the main femorotibial part of the stifle?",
                    ["Femur and tibia", "Femur and fibula", "Tibia and tarsus", "Patella and fibula"], 0,
                    "Correct. The femorotibial articulation is between the femur and tibia."
                ),
                q(
                    "Which fibrocartilaginous structures improve congruity within the stifle joint?",
                    ["Menisci", "Acetabular labra", "Intervertebral discs", "Coronary bands"], 0,
                    "Correct. The menisci improve congruity and load distribution in the stifle."
                )
            ]
        if "movements of the stifle" in text or "ligament placement" in text:
            return [
                q(
                    "Which movement is most strongly limited by the cruciate ligaments in the stifle?",
                    ["Excessive cranial-caudal translation and rotation", "Abduction of the digits", "Extension of the elbow", "Flexion of the shoulder"], 0,
                    "Correct. Cruciate ligaments limit abnormal translation and internal rotational instability."
                ),
                q(
                    "Why are the stifle ligaments arranged in relation to joint movement?",
                    ["They stabilise the joint through its range of flexion and extension", "They produce synovial fluid during motion", "They replace the need for menisci", "They allow unrestricted internal rotation"], 0,
                    "Correct. Ligament placement reflects the need to stabilise the moving joint."
                )
            ]
        if "patellar ligament" in text:
            return [
                q(
                    "What is a key difference between the canine patellar ligament and that of the horse?",
                    ["Dogs have a single patellar ligament whereas horses have three", "Dogs have no patellar ligament", "Horses lack a tibial tuberosity", "Bovines have a single patellar ligament like the dog"], 0,
                    "Correct. Dogs have one patellar ligament; horses have three."
                ),
                q(
                    "The multiple patellar ligaments of the horse are functionally important because they contribute to:",
                    ["The stay apparatus and patellar locking mechanism", "Formation of the hock point", "Flexion of the fetlock", "Innervation of the quadriceps"], 0,
                    "Correct. The equine patellar ligaments contribute to the stay apparatus."
                )
            ]
        if "cruciate ligaments" in text:
            return [
                q(
                    "Which abnormal movement is specifically resisted by intact cruciate ligaments in the stifle?",
                    ["Internal rotation and cranial-caudal instability", "Extension of the tarsus", "Abduction of the hip", "Retraction of the limb"], 0,
                    "Correct. Cruciate ligaments are fundamental to resisting rotational and translational instability."
                ),
                q(
                    "Rupture of the cranial cruciate ligament most directly compromises which feature of the stifle?",
                    ["Joint stability", "Digital flexion strength", "Pelvic symmetry", "Sciatic nerve function"], 0,
                    "Correct. Cranial cruciate rupture causes mechanical instability of the stifle."
                )
            ]

    if "thermal comfort" in text and "poultry" in text:
        return [
            q(
                "What is the most likely consequence of keeping chicks below their thermal comfort zone?",
                ["Huddling with reduced feed intake and poorer growth", "Improved feed conversion with no behavioural change", "Immediate cyanosis from cardiac shunting", "Loss of egg shell pigmentation only"],
                0,
                "Correct. Chicks below their thermal comfort zone tend to huddle, eat less effectively, and perform poorly."
            ),
            q(
                "What is the main reason thermal comfort zones matter in poultry housing design?",
                ["They influence welfare, growth, feed efficiency, and disease risk", "They only affect feather colour", "They are relevant only during transport", "They remove the need for ventilation control"],
                0,
                "Correct. Thermal comfort affects welfare and production, so it is central to poultry management."
            )
        ]

    if has_regex(text, [r"\breproductive\b", r"\boestr", r"\bestrus\b", r"\bestrous\b", r"\bpregnan", r"\bdystocia\b", r"\buter", r"\bovar", r"\btestis\b", r"\bsemen\b", r"\bparturition\b", r"\bmammary\b"]):
        if "species-specific" in text or "species specific" in text:
            return [
                q(
                "What most commonly makes reproductive case management differ between species?",
                    ["Reproductive anatomy, physiology, and cycle characteristics vary between species", "All domestic species have identical reproductive physiology", "Species only differ in body size, not reproduction", "The legal framework removes any biological differences"],
                    0,
                    "Correct. Species differences in anatomy and physiology strongly affect reproductive diagnosis and management."
                ),
                q(
                    "Which factor most directly changes reproductive case planning between species?",
                    ["Differences in reproductive cycle timing and placentation", "Coat colour", "Whether the patient has a microchip", "The preferred brand of ultrasound gel"],
                    0,
                    "Correct. Cycle timing, anatomy, and placentation are examples of species-specific factors that change reproductive planning."
                )
            ]
        return [
            q(
                "When approaching a reproductive case, which first principle best guides the plan?",
                ["Localise the problem within the reproductive system and consider species-specific physiology", "Assume the same plan applies to every species", "Ignore breeding history until after treatment", "Treat every case as infectious first"],
                0,
                "Correct. Reproductive cases are approached by localisation, history, and species-specific physiology."
            ),
            q(
                "Which part of the history is especially useful in a reproductive case?",
                ["Breeding history and cycle timing", "Only vaccination status", "Only body condition score", "Only travel history"],
                0,
                "Correct. Breeding history and timing are often central to reproductive case interpretation."
            )
        ]

    if has_regex(text, [r"\bowner\b", r"\bcare options\b", r"\binformed consent\b", r"\bconsent\b"]):
        return [
            q(
                "Which element is essential for valid owner decision-making about care options?",
                ["Discussion of risks, benefits, costs, limitations, and realistic alternatives", "Only the clinician's preferred option", "Only the final diagnosis", "Only the expected cost"],
                0,
                "Correct. Good consent and shared decision-making require balanced discussion of options, risks, and limitations."
            ),
            q(
                "Which approach best supports informed owner decision-making?",
                ["Explain uncertainties and likely outcomes of each reasonable option", "Recommend one option without discussing alternatives", "Delay discussion until discharge", "Use technical jargon without clarification"],
                0,
                "Correct. Owners need understandable explanation of options, uncertainty, and likely outcomes."
            )
        ]

    if "normal reference range" in text or "normal reference ranges" in text:
        return [
            q(
                "What is the main reason normal reference ranges must be understood before identifying disease?",
                ["Abnormality can only be recognised against an appropriate normal baseline", "Reference ranges are irrelevant if the animal appears unwell", "They only matter in pathology labs", "They are identical across all species and ages"],
                0,
                "Correct. You need an appropriate normal baseline before you can decide whether a finding is abnormal."
            ),
            q(
                "Which factor can make a reference interval inappropriate if ignored?",
                ["Species or age differences", "The colour of the examination room", "Who owns the patient", "Whether the finding is written in capital letters"],
                0,
                "Correct. Reference interpretation depends on the correct species, age, and context."
            )
        ]

    if "proteinuria" in text:
        return [
            q(
                "Persistent proteinuria most strongly suggests the possibility of:",
                ["Ongoing renal disease or glomerular injury", "An isolated musculoskeletal lesion", "A normal physiological response in every patient", "Primary respiratory failure"],
                0,
                "Correct. Persistent proteinuria can indicate clinically significant renal disease, especially glomerular pathology."
            ),
            q(
                "Which test is commonly used to quantify the severity of proteinuria?",
                ["Urine protein:creatinine ratio", "Packed cell volume", "Activated clotting time", "Total serum bilirubin"],
                0,
                "Correct. UPC is commonly used to quantify proteinuria."
            )
        ]

    if "anaemia" in text:
        return [
            q(
                "Which clinical sign is classically associated with anaemia?",
                ["Pale mucous membranes", "Marked polyphagia as the defining sign", "Inspiratory stridor", "Generalised pruritus"], 0,
                "Correct. Pallor is a classic clinical sign of anaemia."
            ),
            q(
                "Which finding most strongly supports regenerative anaemia?",
                ["Evidence of increased immature erythrocytes", "Persistent absence of regeneration after blood loss", "A stress leukogram only", "Isolated thrombocytosis"], 0,
                "Correct. Regenerative anaemia is supported by evidence of an appropriate immature red cell response."
            )
        ]

    if has_regex(text, [r"\bairway\b", r"\bintubation\b", r"\binduce anaesthesia\b", r"\bvolatile agent\b"]):
        return [
            q(
                "What is the main reason to protect the airway during anaesthesia?",
                ["To maintain oxygen delivery and reduce the risk of airway obstruction or aspiration", "To increase the vaporiser setting automatically", "To avoid all monitoring", "To replace patient positioning"], 0,
                "Correct. Airway protection is central to oxygenation and patient safety under anaesthesia."
            ),
            q(
                "After induction, what is a key sign that airway management should be reassessed urgently?",
                ["Poor chest movement with absent airflow", "Normal capnography and pink mucous membranes", "A stable heart rate only", "A warm ear pinna"], 0,
                "Correct. Poor airflow and inadequate chest movement suggest an airway problem that needs urgent reassessment."
            )
        ]

    if has_regex(text, [r"\bhalsted", r"\bhaemostasis\b", r"\bretraction\b", r"\blavage\b", r"\bdissection\b"]):
        return [
            q(
                "Which principle best reflects Halsted's approach to tissue handling?",
                ["Minimise trauma and preserve tissue viability", "Retract as forcefully as possible", "Prioritise speed over haemostasis", "Avoid lavage in contaminated surgery"], 0,
                "Correct. Halsted's principles emphasise gentle technique and preservation of tissue viability."
            ),
            q(
                "Why is effective haemostasis important during surgery?",
                ["It improves visibility and reduces tissue damage from uncontrolled bleeding", "It eliminates the need for asepsis", "It makes tissue retraction unnecessary", "It replaces postoperative monitoring"], 0,
                "Correct. Good haemostasis improves visibility and limits avoidable tissue trauma."
            )
        ]

    if has_regex(text, [r"\bbody temperature\b", r"\btemperature monitoring\b"]):
        return [
            q(
                "Why is body temperature monitoring important during anaesthesia?",
                ["Anaesthetised patients commonly lose heat and may become hypothermic", "It is only relevant in reptiles", "It replaces cardiovascular monitoring", "It rises reliably during anaesthesia"], 0,
                "Correct. Anaesthetised patients commonly lose heat and should be monitored for hypothermia."
            ),
            q(
                "What is a common consequence of significant peri-anaesthetic hypothermia?",
                ["Delayed recovery and altered drug metabolism", "Immediate polycythaemia", "Improved tissue perfusion", "Guaranteed adequate analgesia"], 0,
                "Correct. Hypothermia can delay recovery and alter physiology and drug handling."
            )
        ]

    if has_regex(text, [r"\bneuromuscular junction\b", r"\bnmj\b"]):
        return [
            q(
                "Which neurotransmitter is released at the neuromuscular junction in skeletal muscle?",
                ["Acetylcholine", "Dopamine", "GABA", "Serotonin"], 0,
                "Correct. Acetylcholine is the neurotransmitter released at the skeletal neuromuscular junction."
            ),
            q(
                "What is the immediate effect of acetylcholine binding at the motor end plate?",
                ["Depolarisation of the muscle membrane", "Inhibition of calcium release from the sarcoplasmic reticulum", "Breakdown of myelin", "Closure of all sodium channels"], 0,
                "Correct. Acetylcholine binding depolarises the motor end plate and initiates contraction."
            )
        ]

    if has_regex(text, [r"\bhierarchy of cns control\b", r"\bcns control of movement\b"]):
        return [
            q(
                "Which part of the nervous system is most directly responsible for final common pathway activation of skeletal muscle?",
                ["Lower motor neurons", "The choroid plexus", "Renal tubules", "The sinoatrial node"], 0,
                "Correct. Lower motor neurons are the final common pathway to skeletal muscle."
            ),
            q(
                "What is the main role of upper motor systems in movement?",
                ["Modulate and organise voluntary movement and posture", "Directly secrete neurotransmitter into muscle", "Produce cerebrospinal fluid", "Control platelet activation"], 0,
                "Correct. Upper motor systems organise and modulate voluntary movement and posture."
            )
        ]

    if "meninges" in text:
        return [
            q(
                "Which meningeal layer lies closest to the brain surface?",
                ["Pia mater", "Dura mater", "Periosteum", "Arachnoid granulation"], 0,
                "Correct. Pia mater closely invests the surface of the brain."
            ),
            q(
                "What is a major function of the meninges?",
                ["Protection and support of the central nervous system", "Generation of action potentials in skeletal muscle", "Filtration of urine", "Production of bile"], 0,
                "Correct. The meninges protect and support the CNS."
            )
        ]

    if has_regex(text, [r"\bfasciola\b", r"\bliver fluke\b"]):
        return [
            q(
                "Which intermediate host is essential in the life cycle of Fasciola hepatica?",
                ["A mud snail", "A flea", "A tick", "A mosquito"], 0,
                "Correct. Fasciola hepatica requires a mud snail as an intermediate host."
            ),
            q(
                "Which site is primarily affected during migration of immature Fasciola hepatica in the definitive host?",
                ["The liver parenchyma", "The myocardium", "The brainstem", "The distal nephron"], 0,
                "Correct. Immature flukes migrate through the liver parenchyma."
            )
        ]

    if has_regex(text, [r"\bsterilisation\b", r"\bdisinfection\b"]):
        return [
            q(
                "What is the key difference between sterilisation and disinfection?",
                ["Sterilisation aims to eliminate all viable microorganisms, whereas disinfection does not necessarily do so", "Disinfection always destroys bacterial endospores more reliably than sterilisation", "Sterilisation is used only on living tissue", "There is no practical difference"], 0,
                "Correct. Sterilisation aims to eliminate all viable microorganisms, including spores."
            ),
            q(
                "Which method is most appropriate when sterility of surgical instruments is required?",
                ["A validated sterilisation process", "Routine surface wiping only", "Cold water rinsing", "Visual inspection alone"], 0,
                "Correct. Sterile instruments require an appropriate validated sterilisation process."
            )
        ]

    if has_regex(text, [r"\bplatyhelminth\b", r"\btrematode\b", r"\bcestode\b", r"\btapeworm\b", r"\bfluke\b"]):
        return [
            q(
                "Which group contains the tapeworms?",
                ["Cestodes", "Trematodes", "Nematodes", "Arthropods"], 0,
                "Correct. Tapeworms belong to the cestodes."
            ),
            q(
                "Which feature is typical of trematodes such as flukes?",
                ["A leaf-like body form in many species", "Segmented proglottids", "A chitinous exoskeleton", "Jointed limbs"], 0,
                "Correct. Many trematodes have a leaf-like body form."
            )
        ]

    if has_regex(text, [r"\bdirectional terms of the eye\b", r"\btear film\b", r"\bpupillary light reflex\b", r"\bpupil diameter\b", r"\bextrinsic muscles of the eye\b"]):
        if "tear film" in text:
            return [
                q(
                    "Which layer of the tear film is produced primarily by meibomian glands?",
                    ["The lipid layer", "The aqueous layer", "The retinal layer", "The uveal layer"], 0,
                    "Correct. Meibomian glands produce the lipid layer of the tear film."
                ),
                q(
                    "What is one major function of the tear film?",
                    ["Lubrication and protection of the corneal surface", "Control of cardiac rhythm", "Activation of neutrophils", "Concentration of urine"], 0,
                    "Correct. The tear film lubricates and protects the ocular surface."
                )
            ]
        if "pupil" in text or "pupillary light reflex" in text:
            return [
                q(
                    "Which parasympathetic response occurs during a normal pupillary light reflex?",
                    ["Constriction of the pupil", "Dilation of the pupil", "Loss of blink reflex", "Retinal detachment"], 0,
                    "Correct. The normal parasympathetic response is pupillary constriction."
                ),
                q(
                    "Which cranial nerve carries the efferent parasympathetic pathway for pupillary constriction?",
                    ["Oculomotor nerve (CN III)", "Optic nerve (CN II)", "Facial nerve (CN VII)", "Vestibulocochlear nerve (CN VIII)"], 0,
                    "Correct. CN III carries the efferent parasympathetic pathway to the pupil."
                )
            ]
        if "extrinsic muscles" in text:
            return [
                q(
                    "Which muscle retracts the globe in species that possess it?",
                    ["Retractor bulbi", "Orbicularis oculi", "Temporalis", "Masseter"], 0,
                    "Correct. Retractor bulbi retracts the globe in species that possess it."
                ),
                q(
                    "Which cranial nerve innervates the dorsal oblique muscle?",
                    ["Trochlear nerve (CN IV)", "Oculomotor nerve (CN III)", "Abducens nerve (CN VI)", "Trigeminal nerve (CN V)"], 0,
                    "Correct. The dorsal oblique muscle is innervated by CN IV."
                )
            ]
        return [
            q(
                "Which directional term correctly describes a structure nearer the nose?",
                ["Medial", "Lateral", "Dorsal", "Caudal"], 0,
                "Correct. Medial means nearer the midline or nose in this context."
            ),
            q(
                "Which directional term correctly describes a structure farther from the midline of the eye?",
                ["Lateral", "Medial", "Rostral", "Deep"], 0,
                "Correct. Lateral describes a structure farther from the midline."
            )
        ]

    if has_regex(text, [r"\bhaccp\b", r"\bhazard analysis and critical control points\b"]):
        return [
            q(
                "What is the purpose of a critical control point in HACCP?",
                ["A step where control can prevent, eliminate, or reduce a food-safety hazard", "A point where product pricing is reviewed", "A stage where all microbiology testing stops", "A point that applies only after retail sale"], 0,
                "Correct. A critical control point is a step where hazard control is essential."
            ),
            q(
                "Which is a biological hazard in food production?",
                ["Salmonella contamination", "Metal fragments", "Cleaning chemical residue", "Damaged packaging only"], 0,
                "Correct. Salmonella is a biological hazard."
            )
        ]

    if has_regex(text, [r"\bcat friendly\b", r"\bdog friendly\b", r"\bspecies-friendly handling\b", r"\bhorse-friendly\b"]):
        return [
            q(
                "What is a key principle of species-friendly handling?",
                ["Reduce fear and stress by adapting the environment and approach to the species", "Use the same restraint method for every species", "Prioritise speed over patient welfare", "Avoid observing body language"], 0,
                "Correct. Species-friendly handling adapts the approach to reduce fear and stress."
            ),
            q(
                "Which sign suggests a patient should be handled more cautiously to reduce distress?",
                ["Escalating defensive body language", "Relaxed posture and normal exploration", "Steady breathing with loose muscles", "Normal grooming behaviour"], 0,
                "Correct. Defensive body language suggests rising distress and the need for a calmer approach."
            )
        ]

    if has_regex(text, [r"\bresponsible, sustainable and safe medicine use\b", r"\bfood producing animals\b", r"\bcomponents of a prescription\b", r"\bmedicated feedstuffs\b"]):
        return [
            q(
                "Which item is an essential component of a valid prescription for food-producing animals?",
                ["Clear animal, drug, dose, and withdrawal information", "Only the owner's surname", "Only the colour of the medicine label", "Only the brand name with no directions"], 0,
                "Correct. Food-animal prescriptions require clear identification, dosing, and withdrawal information."
            ),
            q(
                "What best describes responsible medicine use in food-producing animals?",
                ["Use medicines only when justified and in a way that protects animal and public health", "Use antimicrobials routinely without review", "Ignore withdrawal periods if response is good", "Choose products solely by cost"], 0,
                "Correct. Responsible use balances clinical need with animal and public health protection."
            )
        ]

    if "congenital heart disease" in text:
        return [
            q(
                "Which finding would make congenital heart disease more likely in a young patient?",
                ["A persistent murmur detected early in life", "Acute onset of vomiting only", "A skin lesion between the digits", "A history of recent orthopaedic trauma"],
                0,
                "Correct. A murmur early in life is a common clue to congenital cardiac disease."
            ),
            q(
                "What is the main reason to distinguish left-to-right from right-to-left shunting?",
                ["It changes pathophysiology, clinical signs, and management decisions", "It only affects auscultation volume", "Both are managed identically", "Shunt direction has no clinical effect"],
                0,
                "Correct. Shunt direction strongly affects physiology and clinical management."
            )
        ]

    if has_regex(text, [r"\bdental radiograph", r"\bdental radiography"]):
        return [
            q(
                "What explains the need for dental radiographs even when the visible crown looks normal?",
                ["Important pathology may be present below the gum line or around the roots", "Radiographs are only used to confirm tooth colour", "They replace the oral examination completely", "They are only useful in rabbits"],
                0,
                "Correct. Dental radiographs are valuable because important pathology may be hidden below the gum line."
            ),
            q(
                "Which problem is particularly likely to be missed without dental radiography?",
                ["Retained roots or periapical disease", "Heart murmurs", "Stifle instability", "Proteinuria"],
                0,
                "Correct. Retained roots and periapical disease are classic examples of pathology missed without radiography."
            )
        ]

    if "aftercare" in text or "post-operative" in text or "postoperative" in text:
        return [
            q(
                "Which is a key component of good surgical aftercare?",
                ["Monitoring pain, wound status, and early complications", "Ignoring appetite and demeanour until suture removal", "Stopping all assessment once the patient is awake", "Using antibiotics in every case regardless of indication"],
                0,
                "Correct. Good aftercare includes monitoring analgesia, wound healing, and complications."
            ),
            q(
                "Which finding during aftercare should prompt reassessment of the plan?",
                ["Increasing pain, swelling, or discharge from the surgical site", "A clean dry wound", "Normal appetite returning", "Improved comfort with treatment"],
                0,
                "Correct. Worsening pain, swelling, or discharge should trigger reassessment."
            )
        ]

    if "periodontal disease" in text or "gingivitis" in text or "periodontitis" in text:
        return [
            q(
                "What is the usual initiating factor in periodontal disease?",
                ["Plaque accumulation at the gingival margin", "Primary enamel agenesis", "Systemic hypertension alone", "Mandibular fracture"],
                0,
                "Correct. Plaque accumulation initiates gingivitis and progression to periodontal disease."
            ),
            q(
                "Which change marks progression from gingivitis to periodontitis?",
                ["Loss of periodontal attachment", "Temporary tooth staining only", "Improved gingival health", "Increased tear production"],
                0,
                "Correct. Periodontitis involves loss of supporting periodontal structures."
            )
        ]

    if "oral examination" in text:
        return [
            q(
                "What is the purpose of a structured oral examination?",
                ["To assess each tooth and soft tissue systematically so disease is not missed", "To look only at the visible incisors", "To replace the need for charting", "To avoid sedation in every patient"],
                0,
                "Correct. A systematic oral examination reduces the chance of missing disease."
            ),
            q(
                "Which finding is particularly easy to miss without a structured oral exam?",
                ["Subtle periodontal or soft tissue lesions", "A femoral fracture", "Proteinuria", "A heart murmur"],
                0,
                "Correct. Oral disease can be subtle and is easily missed without a systematic exam."
            )
        ]

    if "pneumonia" in text or "bronchopneumonia" in text or "interstitial" in text or "granulomatous pneumonia" in text:
        return [
            q(
                "Which distribution is classically associated with bronchopneumonia?",
                ["Cranioventral lung consolidation", "Diffuse emphysema only", "Focal kidney infarction", "Caudodorsal pleural fibrosis only"],
                0,
                "Correct. Bronchopneumonia classically affects the cranioventral lung."
            ),
            q(
                "What makes lesion distribution useful when interpreting pneumonia?",
                ["It helps narrow the likely type and pathogenesis of the disease", "It has no diagnostic value", "It only matters in birds", "It replaces histopathology in every case"],
                0,
                "Correct. Distribution and appearance can help distinguish different forms of pneumonia."
            )
        ]

    if has_regex(text, [r"\bsurveillance\b", r"\bnotifiable disease", r"\bfmd\b", r"\bfoot and mouth\b", r"\bpublic health\b"]):
        return [
            q(
                "What is the main function of surveillance systems in animal health?",
                ["They help detect, monitor, and respond to disease threats at population level", "They only matter after eradication is complete", "They are unrelated to public health", "They replace clinical examination of individual animals"],
                0,
                "Correct. Surveillance supports early detection and control of important diseases."
            ),
            q(
                "What is a major reason for rapid reporting of suspected notifiable disease?",
                ["Early official action helps limit spread and protect animal and public health", "It removes the need for diagnosis", "It is only for record keeping", "It is mainly about insurance paperwork"],
                0,
                "Correct. Rapid reporting supports early containment and official response."
            )
        ]

    if has_regex(text, [r"\btransport legislation\b", r"\bfood animal\b", r"\bspc\b", r"\bwithdrawal\b", r"\babattoir\b", r"\binspection\b", r"\bspoilage\b"]):
        return [
            q(
                "When prescribing in food animals, what is a key legal check before treatment?",
                ["Whether the drug use and withdrawal requirements are appropriate for the animal and product chain", "Whether the label colour matches the species", "Whether the owner requests a shorter withdrawal time", "Whether the patient is housed outdoors"],
                0,
                "Correct. Food animal prescribing requires attention to legal use and withdrawal requirements."
            ),
            q(
                "What is the main value of accurate medicine recording in food animal practice?",
                ["It supports traceability, legal compliance, and food safety", "It replaces clinical reasoning", "It is only needed for vaccines", "It has no link to public health"],
                0,
                "Correct. Record keeping is important for traceability, compliance, and public health protection."
            )
        ]

    if has_regex(text, [r"\bblood typing\b", r"\bcompatibility\b", r"\btransfusion\b"]):
        return [
            q(
                "What is the main purpose of compatibility assessment before transfusion?",
                ["It reduces the risk of acute haemolytic transfusion reactions", "It guarantees the same packed cell volume in donor and recipient", "It removes the need for monitoring during transfusion", "It is only relevant in horses"],
                0,
                "Correct. Compatibility assessment helps reduce serious transfusion reactions."
            ),
            q(
                "Which patient especially needs blood typing before a first transfusion?",
                ["A cat", "A dog with no transfusion history", "A rabbit under sedation", "A calf with a fracture"],
                0,
                "Correct. Cats have naturally occurring alloantibodies, so blood typing before a first transfusion is especially important."
            )
        ]

    if has_regex(text, [r"\bvaccin", r"\bbsava\b", r"\bwsava\b"]):
        return [
            q(
                "Which factor most strongly affects the choice of vaccine schedule in a dog?",
                ["Age, previous vaccination history, and core versus non-core risk assessment", "Coat colour only", "Whether the dog eats dry food", "The time of day the appointment was booked"], 0,
                "Correct. Vaccine scheduling depends on age, prior vaccines, and risk-based decisions about core and non-core cover."
            ),
            q(
                "According to modern vaccination-guideline principles, what is the purpose of core vaccines?",
                ["To protect against infections of widespread significance and high clinical importance", "To cover every pathogen the dog could ever encounter", "To replace parasite control", "To be given monthly throughout life"], 0,
                "Correct. Core vaccines target infections of major clinical importance and broad relevance."
            )
        ]

    if has_regex(text, [r"\bfeline\b", r"\bcats?\b", r"\bcalicivirus\b", r"\bherpesvirus\b", r"\bchlamydia felis\b", r"\bmycoplasma\b", r"\bbordetella\b"]) and has_regex(text, [r"\bupper respiratory tract\b", r"\burt\b"]):
        return [
            q(
                "Which sign is commonly associated with feline upper respiratory tract infection?",
                ["Sneezing with nasal or ocular discharge", "Marked ascites", "Plantigrade stance", "Generalised lymphadenopathy as the only sign"], 0,
                "Correct. Sneezing and nasal or ocular discharge are common features of feline URT infection."
            ),
            q(
                "Which infectious agent is a common cause of feline upper respiratory tract disease?",
                ["Feline herpesvirus-1", "Babesia canis", "Dictyocaulus viviparus", "Brucella abortus"], 0,
                "Correct. FHV-1 is a common cause of feline upper respiratory tract disease."
            )
        ]

    if has_regex(text, [r"\bequine\b", r"\bhorse\b"]) and has_regex(text, [r"\bupper respiratory tract\b", r"\burt\b"]):
        return [
            q(
                "Which structure is part of the equine upper respiratory tract?",
                ["The pharynx", "The alveolus", "The mitral valve", "The renal pelvis"], 0,
                "Correct. The pharynx is part of the upper respiratory tract."
            ),
            q(
                "Which sign most strongly supports upper respiratory tract disease in the horse?",
                ["Inspiratory noise associated with airflow obstruction", "Polyuria with isosthenuria", "Petechiation on mucous membranes only", "Plantigrade stance"], 0,
                "Correct. Upper respiratory tract disease commonly causes inspiratory noise and airflow limitation."
            )
        ]

    if has_regex(text, [r"\bovine\b", r"\bovine upper respiratory\b", r"\bovine respiratory\b", r"\bovine urt\b", r"\bovine.*nasal discharge", r"\bsheep\b", r"\bovine|ovine\b"]) and has_regex(text, [r"\bupper respiratory tract\b", r"\burt\b", r"\bnasal discharge\b"]):
        return [
            q(
                "Which sign is most consistent with upper respiratory tract disease rather than lower respiratory tract disease in ruminants?",
                ["Inspiratory stertor or stridor", "Crackles over the lung fields only", "Exercise-induced cyanosis only", "Isolated polyphagia"], 0,
                "Correct. Upper airway disease commonly produces inspiratory noise such as stertor or stridor."
            ),
            q(
                "Which diagnosis would be reasonable to include among differentials for ovine upper respiratory tract disease?",
                ["Space-occupying lesions or inflammatory disease affecting the nasal passages", "Primary glomerulonephritis", "Portosystemic shunt", "Patellar luxation"], 0,
                "Correct. Nasal passage disease and space-occupying lesions are relevant differentials for ovine URT disease."
            )
        ]

    if has_regex(text, [r"\bdiagnostic techniques\b", r"\bfurther investigate cardiac function\b", r"\bfurther evaluate the respiratory tract\b", r"\bdiagnostic approach\b"]):
        if has_regex(text, [r"\bcardiac\b", r"\bcardiology\b", r"\bheart\b"]):
            return [
                q(
                    "Which diagnostic test is especially useful for assessing electrical activity of the heart?",
                    ["Electrocardiography", "Urinalysis", "Faecal flotation", "Skin scraping"], 0,
                    "Correct. ECG is used to assess cardiac electrical activity and rhythm."
                ),
                q(
                    "Which technique is most useful for evaluating cardiac structure and blood flow in detail?",
                    ["Echocardiography", "Ophthalmoscopy", "Nerve conduction studies", "Abdominocentesis"], 0,
                    "Correct. Echocardiography is central to structural and functional cardiac assessment."
                )
            ]
        if has_regex(text, [r"\brespiratory tract\b", r"\bnasal discharge\b", r"\bdyspnoea\b", r"\bcough"]) or "equine respiratory" in text:
            return [
                q(
                    "Which diagnostic technique is especially useful for direct visual assessment of the upper respiratory tract?",
                    ["Endoscopy", "Electrocardiography", "ACTH stimulation testing", "Bone marrow aspiration"], 0,
                    "Correct. Endoscopy is especially useful for direct visual assessment of the upper respiratory tract."
                ),
                q(
                    "Which factor most strongly determines the most suitable respiratory diagnostic technique?",
                    ["The anatomical region of interest and the clinical presentation", "The day of the week", "The colour of the endoscope", "Whether the patient has eaten recently"], 0,
                    "Correct. Respiratory diagnostic technique choice depends on the suspected site of disease and presentation."
                )
            ]

    if has_regex(text, [r"\bimaging modality\b", r"\bct\b", r"\bradiograph", r"\bultrasound\b"]):
        return [
            q(
                "What is a major advantage of CT over radiography in complex anatomical regions?",
                ["It reduces superimposition by providing cross-sectional imaging", "It uses no ionising radiation", "It always provides better soft tissue contrast than MRI", "It removes the need for positioning"],
                0,
                "Correct. CT reduces superimposition and is useful in complex regions."
            ),
            q(
                "Which factor should guide imaging modality choice most strongly?",
                ["The clinical question and the strengths and limits of each modality", "Which machine is nearest the door", "Whether the image can be printed in colour", "Whether the case is in the morning"],
                0,
                "Correct. Imaging modality choice should be driven by the clinical question and each modality's strengths."
            )
        ]

    if any(k in text for k in ["mobility score", "mobility scoring", "lameness score"]):
        return [
            q(
                "In a lameness or mobility scoring system, what does a higher score usually indicate?",
                ["More severe gait abnormality or compromised locomotion", "Improved locomotor performance", "Normal gait with no welfare concern", "Reduced need for reassessment"], 0,
                "Correct. Higher mobility or lameness scores generally indicate more severe gait abnormality."
            ),
            q(
                "What is the main benefit of repeatable mobility scoring on farm?",
                ["It supports consistent monitoring of lameness prevalence and response to interventions", "It replaces clinical examination of individual animals", "It only matters for legal paperwork", "It is useful only if done once"], 0,
                "Correct. Repeatable scoring helps monitor herd-level lameness and response to management changes."
            )
        ]

    if any(k in text for k in ["controlled drug", "drugs and the law", "prescribing", "prescription category"]):
        return [
            q(
                "What makes controlled drug categories important to the veterinary surgeon?",
                ["They determine legal requirements for storage, record keeping, prescribing, and supply", "They only affect the colour of the label", "They are unrelated to legal responsibility", "They apply only in human hospitals"], 0,
                "Correct. Controlled drug categories affect legal handling, storage, prescribing, and record keeping."
            ),
            q(
                "Which is a key legal duty when handling controlled drugs in practice?",
                ["Maintain compliant storage and accurate records", "Store them with any general consumable", "Delegate legal responsibility to the owner", "Treat all schedules identically without checking the law"], 0,
                "Correct. Controlled drugs require compliant storage and appropriate records."
            )
        ]

    if any(k in text for k in ["triage", "primary survey", "secondary survey", "emergency database", "hypovolaemic shock", "dehydration"]):
        return [
            q(
                "What is the first aim of triage and the primary survey in an emergency patient?",
                ["Identify and stabilise immediately life-threatening abnormalities", "Establish the final diagnosis before treatment", "Perform every non-urgent test first", "Delay intervention until all history is complete"], 0,
                "Correct. Triage and primary survey focus on immediate threats to life."
            ),
            q(
                "Which finding most strongly supports hypovolaemic shock rather than simple dehydration alone?",
                ["Poor pulse quality with evidence of cardiovascular compromise", "Normal perfusion with a normal heart rate", "A dry hair coat only", "Isolated gingivitis"], 0,
                "Correct. Hypovolaemic shock causes clinically important cardiovascular compromise."
            )
        ]

    if any(k in text for k in ["oxygen cylinder", "oxygen concentrator", "scavenging", "anaesthetic machine", "patient safety features"]):
        return [
            q(
                "What is the purpose of scavenging on an anaesthetic machine?",
                ["To remove waste anaesthetic gases from the working environment", "To increase inspired carbon dioxide", "To replace oxygen flowmeters", "To humidify the breathing system only"], 0,
                "Correct. Scavenging removes waste anaesthetic gases and protects personnel."
            ),
            q(
                "What makes correct storage and handling essential for oxygen cylinders?",
                ["They are high-pressure systems and can become dangerous if mishandled", "They contain no stored energy", "Storage only matters once the cylinder is empty", "They can safely be left unsecured beside the machine"], 0,
                "Correct. Oxygen cylinders are high-pressure systems and must be handled safely."
            )
        ]

    if any(k in text for k in ["calcium disorder", "hypercalcaemia", "hypocalcaemia", "pupd"]):
        return [
            q(
                "Which sign is commonly associated with clinically significant hypercalcaemia in dogs and cats?",
                ["Polyuria and polydipsia", "Marked regenerative anaemia", "Severe pruritic dermatitis", "Immediate cyanosis"], 0,
                "Correct. Hypercalcaemia commonly causes PUPD among other systemic signs."
            ),
            q(
                "What links calcium disorders to a diagnostic approach for PUPD?",
                ["Calcium abnormalities can impair renal concentrating ability and contribute to PUPD", "They affect only the musculoskeletal system", "They never alter renal function", "They are relevant only in poultry"], 0,
                "Correct. Calcium disorders can interfere with renal concentrating ability and lead to PUPD."
            )
        ]

    if any(k in text for k in ["vestibular", "head tilt", "nystagmus", "wonky cat", "dizzy sheep"]):
        return [
            q(
                "Which finding is most strongly associated with vestibular dysfunction?",
                ["Head tilt with pathological nystagmus", "Bilateral loss of menace only", "Polyuria with isosthenuria", "Generalised lymphadenopathy"], 0,
                "Correct. Head tilt and nystagmus are classic vestibular signs."
            ),
            q(
                "What is the value of lesion localisation in a vestibular case?",
                ["It helps distinguish peripheral from central disease and narrows differentials", "It immediately identifies the infectious agent", "It removes the need for neurological examination", "It is only relevant after surgery"], 0,
                "Correct. Localisation helps distinguish peripheral from central vestibular disease."
            )
        ]

    if any(k in text for k in ["fitting dog", "seizure", "forebrain"]):
        return [
            q(
                "Which feature most strongly supports a forebrain seizure disorder?",
                ["Episodic loss of normal awareness with motor activity and post-ictal change", "A persistent orthopaedic lameness", "Continuous vestibular ataxia between episodes", "A normal event witnessed during sleep only"], 0,
                "Correct. Seizures are episodic events often followed by a post-ictal period."
            ),
            q(
                "What is the value of deciding whether a collapse event was seizure or syncope?",
                ["The differential diagnoses and next investigations are different", "Both are worked up identically", "It matters only for writing the record", "Neither affects treatment planning"], 0,
                "Correct. Seizure and syncope have different differential lists and investigations."
            )
        ]

    if "lower motor neuron" in text:
        return [
            q(
                "Which sign best supports a lower motor neuron lesion?",
                ["Reduced spinal reflexes with decreased muscle tone", "Increased extensor tone with normal muscle bulk", "Compulsive circling", "Vertical nystagmus"], 0,
                "Correct. Lower motor neuron lesions typically reduce reflexes and muscle tone."
            ),
            q(
                "What causes rapid muscle atrophy in many lower motor neuron lesions?",
                ["Loss of innervation removes trophic support to the muscle", "They increase motor unit recruitment", "They cause primary glomerular disease", "They improve neuromuscular transmission"], 0,
                "Correct. Denervation causes rapid neurogenic muscle atrophy."
            )
        ]

    if "upper motor neuron" in text:
        return [
            q(
                "Which sign best supports an upper motor neuron lesion?",
                ["Increased tone with normal or exaggerated spinal reflexes", "Flaccid paresis with absent reflexes", "Loss of menace response only", "Generalised lymphadenopathy"], 0,
                "Correct. Upper motor neuron lesions usually produce increased tone and retained or exaggerated reflexes."
            ),
            q(
                "What is the main effect of upper motor neuron lesions on gait?",
                ["Paresis with spasticity", "Purely vestibular ataxia", "Only cranial nerve deficits", "Marked regenerative anaemia"], 0,
                "Correct. Upper motor neuron disease commonly causes spastic paresis."
            )
        ]

    if "blood brain barrier" in text:
        return [
            q(
                "What is the main function of the blood-brain barrier?",
                ["To restrict movement of many substances from blood into neural tissue", "To produce cerebrospinal fluid in the ventricles", "To generate action potentials in peripheral nerves", "To anchor the cerebellum to the skull"], 0,
                "Correct. The blood-brain barrier regulates which substances reach neural tissue."
            ),
            q(
                "Which structure contributes most directly to blood-brain barrier function?",
                ["Tight junctions between cerebral capillary endothelial cells", "The annulus fibrosus", "Synovial villi", "Glomerular podocytes"], 0,
                "Correct. Tight junctions in CNS capillary endothelium are central to blood-brain barrier function."
            )
        ]

    if "ventricles of the brain" in text or "circulation of csf" in text or "ventricular system" in text:
        return [
            q(
                "Where is cerebrospinal fluid produced most of the time?",
                ["The choroid plexus", "The caudate nucleus", "The meninges only", "The neuromuscular junction"], 0,
                "Correct. CSF is produced mainly by the choroid plexus."
            ),
            q(
                "Which statement about CSF flow is correct?",
                ["It moves through the ventricular system before entering the subarachnoid space", "It flows from the pleural cavity into the lateral ventricles", "It is stored only in the epidural space", "It never communicates with the subarachnoid space"], 0,
                "Correct. CSF circulates through the ventricles and into the subarachnoid space."
            )
        ]

    if "cerebral cortex" in text:
        return [
            q(
                "A lesion in the cerebral cortex is most likely to affect which function?",
                ["Conscious perception and voluntary behaviour", "Primary urine concentration", "Platelet production", "Carpal tendon elasticity"], 0,
                "Correct. The cerebral cortex is central to conscious perception, behaviour, and voluntary motor planning."
            ),
            q(
                "Which sign would make forebrain disease more likely than peripheral nerve disease?",
                ["Altered behaviour with contralateral postural reaction deficits", "Flaccid paresis with reduced reflexes", "Exercise-induced lameness only", "Loss of femoral pulse"], 0,
                "Correct. Behaviour change and contralateral postural deficits support forebrain disease."
            )
        ]

    if any(k in text for k in ["leukopenia", "leukocytosis", "leukogram"]):
        return [
            q(
                "What investigation is especially useful after identifying leukopenia or leukocytosis on an automated count?",
                ["Blood smear review", "Urine protein:creatinine ratio", "Thoracic ultrasound only", "ACTH stimulation testing"], 0,
                "Correct. Blood smear review is an important next step when evaluating leukogram abnormalities."
            ),
            q(
                "A left shift on the leukogram most strongly suggests:",
                ["Increased neutrophil demand associated with inflammation", "Regenerative anaemia", "Primary thrombocytopenia", "A normal feline leukogram"], 0,
                "Correct. A left shift indicates increased neutrophil demand and release of immature cells."
            )
        ]

    if any(k in text for k in ["things aren't going to plan during anaesthesia", "hypotension during anaesthesia", "spo2", "bradycardia during anaesthesia", "tachycardia during anaesthesia"]):
        return [
            q(
                "If SpO2 falls during anaesthesia, what is the first priority?",
                ["Check the patient and airway while ensuring oxygen delivery is adequate", "Increase anaesthetic depth immediately", "Ignore the reading unless blood pressure also falls", "Disconnect the breathing system"], 0,
                "Correct. Falling SpO2 should trigger rapid assessment of the patient, airway, and oxygen delivery."
            ),
            q(
                "Which intervention is commonly used when hypotension persists during anaesthesia?",
                ["Review anaesthetic depth and support circulation appropriately", "Increase vaporiser setting regardless of cause", "Stop all monitoring to reduce stress", "Assume it is always equipment error"], 0,
                "Correct. Persistent hypotension requires reassessment of anaesthetic depth and circulatory support."
            )
        ]

    if any(k in text for k in ["officialveterinarian", "official veterinarian", "slaughter transport", "transportation of animals"]):
        return [
            q(
                "What is a core duty of the Official Veterinarian in relation to slaughter transport?",
                ["Protect animal welfare and ensure relevant legal requirements are met", "Issue all transport licences without inspection", "Replace the farmer's responsibility for loading", "Set retail prices for meat products"], 0,
                "Correct. The Official Veterinarian has key legal and welfare responsibilities in this context."
            ),
            q(
                "Which factor is most important when deciding if an animal is fit for transport?",
                ["Whether it can travel without avoidable pain or suffering", "Whether the destination is nearby", "Whether feed was offered that morning", "Whether the lorry is brightly marked"], 0,
                "Correct. Fitness for transport is primarily a welfare assessment."
            )
        ]

    if has_regex(text, [r"\bdiuretic", r"\bheart failure\b", r"\bpimobendan\b", r"\bace inhibitor\b", r"\bcardiac drugs\b"]):
        if "mechanism" in text:
            return [
                q(
                    "Loop diuretics such as furosemide act mainly at which part of the nephron?",
                    ["Thick ascending limb of the loop of Henle", "Proximal convoluted tubule only", "Collecting duct under aldosterone control", "Glomerular basement membrane"], 0,
                    "Correct. Loop diuretics mainly inhibit transport in the thick ascending limb."
                ),
                q(
                    "What is the main therapeutic effect of diuretics in congestive heart failure?",
                    ["Reduce fluid overload and venous congestion", "Increase myocardial oxygen demand", "Cause deliberate sodium retention", "Replace the need for all other cardiac drugs"], 0,
                    "Correct. Diuretics are used mainly to reduce congestion and fluid overload."
                )
            ]
        if "unwanted effects" in text or "avoid" in text or "modified" in text:
            return [
                q(
                    "Which adverse effect is a recognised risk of aggressive diuretic therapy?",
                    ["Dehydration and pre-renal azotaemia", "Severe hyperglycaemia in every patient", "Immediate regenerative anaemia", "Obligate bradyarrhythmia"], 0,
                    "Correct. Excessive diuresis can cause dehydration and worsen renal perfusion."
                ),
                q(
                    "What is a sensible way to reduce complications during diuretic treatment?",
                    ["Monitor hydration, renal values, and electrolytes and adjust dose accordingly", "Increase the dose at every visit regardless of response", "Stop reassessing the patient once coughing improves", "Use diuretics without checking renal function"], 0,
                    "Correct. Monitoring hydration and renal parameters helps limit diuretic complications."
                )
            ]
        return [
            q(
                "Which drug class is used primarily to relieve pulmonary oedema in left-sided congestive heart failure?",
                ["Diuretics", "Anthelmintics", "Prokinetics", "Local anaesthetics"], 0,
                "Correct. Diuretics are central to relieving fluid overload in congestive heart failure."
            ),
            q(
                "Which statement best explains why multiple cardiac drug classes are often combined in heart disease?",
                ["Different drugs target different parts of the pathophysiology", "All cardiac drugs have the same mechanism", "Combination therapy is used only to reduce tablet numbers", "Drug choice is unrelated to the underlying lesion"], 0,
                "Correct. Combination therapy is used because different drugs address different pathophysiologic problems."
            )
        ]

    if has_regex(text, [r"\brespiratory defence\b", r"\bairway inflammation\b", r"\bbronchiectasis\b", r"\bguttural pouch\b", r"\bairway secretions\b", r"\bairway neoplastic\b", r"\brespiratory tract\b"]):
        if "terms for inflammation" in text:
            return [
                q(
                    "Which term correctly describes inflammation of the trachea?",
                    ["Tracheitis", "Rhinitis", "Pleuritis", "Bronchiectasis"], 0,
                    "Correct. Inflammation of the trachea is tracheitis."
                ),
                q(
                    "Which term correctly describes inflammation of the nasal cavity?",
                    ["Rhinitis", "Laryngitis", "Bronchiolitis", "Pneumothorax"], 0,
                    "Correct. Inflammation of the nasal cavity is rhinitis."
                )
            ]
        if "acute inflammation" in text or "secretions" in text or "exudates" in text:
            return [
                q(
                    "Which airway exudate is most strongly associated with a neutrophil-rich inflammatory response?",
                    ["Purulent exudate", "Transudate with very low protein", "Purely gaseous distension", "Fibrous scar tissue only"], 0,
                    "Correct. Purulent exudate is associated with neutrophilic inflammation."
                ),
                q(
                    "What is a common functional consequence of acute airway inflammation?",
                    ["Airway narrowing with impaired airflow", "Improved mucociliary clearance", "Loss of alveolar type II cells only", "Immediate nephron damage"], 0,
                    "Correct. Acute airway inflammation commonly narrows airways and impairs airflow."
                )
            ]
        if "bronchiectasis" in text or "polyps" in text:
            return [
                q(
                    "Bronchiectasis is best described as:",
                    ["Permanent abnormal dilation of bronchi", "Acute collapse of alveoli only", "Inflammation confined to the pleura", "A normal ageing change in the lung"], 0,
                    "Correct. Bronchiectasis is permanent abnormal dilation of the bronchi."
                ),
                q(
                    "Nasopharyngeal polyps are most likely to cause which presentation?",
                    ["Upper airway noise or nasal obstruction", "Polyuria and polydipsia", "Pelvic limb paresis", "Protein-losing nephropathy"], 0,
                    "Correct. Nasopharyngeal polyps commonly cause upper airway obstruction signs."
                )
            ]
        if "guttural pouch" in text:
            return [
                q(
                    "What makes guttural pouch mycosis particularly dangerous in the horse?",
                    ["It can erode adjacent arteries and cause severe haemorrhage", "It always causes renal failure first", "It is limited to the skin of the pinna", "It prevents hoof horn formation"], 0,
                    "Correct. Guttural pouch mycosis is dangerous because of the risk of arterial erosion and haemorrhage."
                ),
                q(
                    "Guttural pouch empyema refers to:",
                    ["Accumulation of purulent material within the guttural pouch", "Air in the pleural space", "A congenital cardiac shunt", "Necrosis of the arytenoid cartilage"], 0,
                    "Correct. Empyema means accumulation of purulent material within the guttural pouch."
                )
            ]
        return [
            q(
                "What is a major consequence of impaired respiratory defence mechanisms?",
                ["Increased susceptibility to infection and airway disease", "Improved clearance of inhaled pathogens", "Guaranteed sterility of the airways", "Elimination of mucus production"], 0,
                "Correct. Failure of respiratory defences predisposes to infection and inflammation."
            ),
            q(
                "Why is mucociliary clearance important in the respiratory tract?",
                ["It helps remove inhaled particles and microorganisms", "It is responsible for surfactant synthesis", "It directly drives diaphragmatic contraction", "It generates the cough reflex in the cerebellum"], 0,
                "Correct. Mucociliary clearance helps remove inhaled pathogens and debris."
            )
        ]

    if has_regex(text, [r"\bfractured tooth\b", r"\bdeciduous teeth\b", r"\bpermanent teeth\b", r"\bmalocclusion\b", r"\bdiscoloured tooth\b", r"\babrasion\b", r"\battrition\b", r"\bexfoliation\b"]):
        if "fracture" in text:
            return [
                q(
                    "Why does a complicated crown fracture usually require treatment rather than monitoring alone?",
                    ["Pulp exposure increases the risk of pain and endodontic infection", "The enamel will reliably regenerate", "The fracture always seals itself within days", "It cannot affect the tooth root"], 0,
                    "Correct. Pulp exposure risks pain and ascending infection, so treatment is usually needed."
                ),
                q(
                    "Which factor most strongly influences management of a fractured tooth?",
                    ["Whether the fracture exposes the pulp and the strategic importance of the tooth", "The colour of the tongue", "Whether the patient ate breakfast", "Whether the owner noticed the fracture on the same day"], 0,
                    "Correct. Pulp exposure and tooth significance are central to fracture management."
                )
            ]
        if "abrasion" in text or "attrition" in text:
            return [
                q(
                    "Attrition is best defined as tooth wear caused by:",
                    ["Tooth-to-tooth contact", "Chemical dissolution by acid only", "Failure of eruption", "Primary periodontal attachment loss"], 0,
                    "Correct. Attrition is tooth wear caused by tooth-to-tooth contact."
                ),
                q(
                    "When assessing a worn tooth, what feature is especially important to determine clinical significance?",
                    ["Whether dentine or pulp is exposed", "Whether the patient has clipped nails", "The colour of the gingiva elsewhere", "Whether the animal prefers dry food"], 0,
                    "Correct. The depth of wear and any pulp exposure determine significance."
                )
            ]
        if "discoloured tooth" in text:
            return [
                q(
                    "What does a discoloured tooth commonly indicate in a dog or cat?",
                    ["Previous pulp haemorrhage or pulp necrosis", "Normal enamel maturation", "Mandatory exfoliation within days", "Primary salivary gland disease"], 0,
                    "Correct. Tooth discolouration often indicates previous pulp injury or necrosis."
                ),
                q(
                    "Which investigation is particularly helpful when assessing a discoloured tooth?",
                    ["Dental radiography", "Thoracic auscultation", "Faecal flotation", "Schirmer tear testing"], 0,
                    "Correct. Dental radiographs help assess pulp and periapical changes."
                )
            ]
        if "deciduous" in text or "permanent" in text or "exfoliation" in text:
            return [
                q(
                    "What is the key difference between deciduous and permanent teeth?",
                    ["Deciduous teeth are the temporary first dentition", "Permanent teeth lack roots", "Deciduous teeth never undergo resorption", "Permanent teeth erupt before deciduous teeth"], 0,
                    "Correct. Deciduous teeth are the temporary first dentition."
                ),
                q(
                    "Why may extraction of a retained deciduous tooth be indicated?",
                    ["It can interfere with eruption and positioning of the permanent tooth", "It improves renal concentrating ability", "It prevents all plaque formation for life", "It is required for every puppy regardless of eruption"], 0,
                    "Correct. Retained deciduous teeth can displace or crowd permanent teeth and should often be removed."
                )
            ]
        return [
            q(
                "What is the main clinical concern with a significant malocclusion?",
                ["Trauma or abnormal wear affecting oral function and welfare", "It guarantees periodontal health", "It is always purely cosmetic", "It only affects coat colour"], 0,
                "Correct. Malocclusions can cause trauma, abnormal wear, and impaired function."
            ),
            q(
                "Which malocclusion problem most often needs intervention?",
                ["One that causes traumatic tooth-to-soft-tissue contact", "A normal scissor bite", "Symmetrical eruption of all permanent teeth", "Pigmentation of the gingiva"], 0,
                "Correct. Intervention is most often required when the malocclusion is traumatic."
            )
        ]

    if has_regex(text, [r"\breversible\b", r"\birreversible\b", r"\bhydropic\b", r"\blipidosis\b", r"\bnecrosis\b", r"\bapoptosis\b", r"\bpus\b", r"\bdystrophic calcification\b", r"\bmetastatic calcification\b"]):
        if "reversible and irreversible cellular injury" in text:
            return [
                q(
                    "Which change most strongly suggests cell injury has become irreversible?",
                    ["Severe membrane damage with inability to restore homeostasis", "Mild reversible cellular swelling", "Temporary glycogen depletion only", "Physiological hypertrophy"], 0,
                    "Correct. Irreversible injury is marked by failure to recover membrane integrity and homeostasis."
                ),
                q(
                    "Which feature is more typical of reversible than irreversible injury?",
                    ["Cell swelling due to disturbed ion homeostasis", "Complete karyolysis", "Membrane rupture with leakage of cell contents", "Coagulative necrosis"], 0,
                    "Correct. Cellular swelling is a classic reversible injury change."
                )
            ]
        if "hydropic" in text or "lipidosis" in text or "fatty change" in text:
            return [
                q(
                    "Hydropic change results mainly from failure of which basic cellular process?",
                    ["Energy-dependent ion pumping across the membrane", "DNA replication in the nucleus", "Synthesis of collagen in fibroblasts", "Binding of oxygen to haemoglobin"], 0,
                    "Correct. Failure of ATP-dependent ion pumps leads to water accumulation and swelling."
                ),
                q(
                    "Fatty change is classically prominent in which organ?",
                    ["Liver", "Cornea", "Articular cartilage", "Mitral valve"], 0,
                    "Correct. Lipidosis is classically prominent in the liver."
                )
            ]
        if "necrosis differs from apoptosis" in text:
            return [
                q(
                    "Which statement best distinguishes apoptosis from necrosis?",
                    ["Apoptosis is a regulated process that usually avoids eliciting marked inflammation", "Apoptosis always causes extensive tissue inflammation", "Necrosis is always physiologic", "Necrosis produces apoptotic bodies"], 0,
                    "Correct. Apoptosis is regulated cell death and typically provokes less inflammation than necrosis."
                ),
                q(
                    "Which process is more likely to be associated with cell swelling and membrane rupture?",
                    ["Necrosis", "Apoptosis", "Mitosis", "Differentiation"], 0,
                    "Correct. Necrosis is associated with swelling, membrane breakdown, and leakage."
                )
            ]
        if "microscopic changes" in text and "necrotic" in text:
            return [
                q(
                    "Which nuclear change is characteristic of necrosis?",
                    ["Karyolysis", "Anisocytosis", "Hyperplasia", "Metaplasia"], 0,
                    "Correct. Karyolysis is one of the classic nuclear changes of necrosis."
                ),
                q(
                    "What typically happens to the cytoplasm of necrotic cells microscopically?",
                    ["It becomes more eosinophilic", "It becomes packed with melanin", "It disappears without any other change", "It develops cilia"], 0,
                    "Correct. Necrotic cells often show increased cytoplasmic eosinophilia."
                )
            ]
        if "types of necrosis" in text:
            return [
                q(
                    "Which type of necrosis is classically associated with ischaemic injury in many solid organs?",
                    ["Coagulative necrosis", "Liquefactive necrosis", "Caseous necrosis", "Fat necrosis only"], 0,
                    "Correct. Coagulative necrosis is classically associated with ischaemic injury in many solid organs."
                ),
                q(
                    "Which type of necrosis is strongly associated with suppurative bacterial infection and high neutrophil enzyme activity?",
                    ["Liquefactive necrosis", "Coagulative necrosis", "Fibrinoid necrosis", "Zenker's necrosis"], 0,
                    "Correct. Liquefactive necrosis is associated with enzymatic digestion, often in suppurative lesions."
                )
            ]
        if "pus" in text:
            return [
                q(
                    "Pus consists mainly of:",
                    ["Neutrophils, cellular debris, and protein-rich fluid", "Erythrocytes only", "Keratin and sebum only", "Platelets and bile pigments"], 0,
                    "Correct. Pus is composed largely of neutrophils, necrotic debris, and protein-rich exudate."
                ),
                q(
                    "Which inflammatory process most commonly leads to pus formation?",
                    ["Suppurative inflammation", "Serous atrophy", "Fibrous ankylosis", "Atelectasis"], 0,
                    "Correct. Pus is a product of suppurative inflammation."
                )
            ]
        if "dystrophic calcification" in text or "metastatic calcification" in text:
            return [
                q(
                    "Dystrophic calcification occurs most characteristically in:",
                    ["Damaged or necrotic tissue despite normal serum calcium", "Normal tissue during severe hypercalcaemia only", "Healthy tissue because of low phosphate", "Red blood cells in circulation"], 0,
                    "Correct. Dystrophic calcification occurs in damaged tissue and does not require hypercalcaemia."
                ),
                q(
                    "Metastatic calcification is most strongly associated with:",
                    ["Hypercalcaemia leading to mineral deposition in otherwise normal tissues", "Purulent inflammation in devitalised tissue only", "Mild reversible cell swelling", "Acute haemorrhage into soft tissues"], 0,
                    "Correct. Metastatic calcification is associated with hypercalcaemia and deposition in normal tissues."
                )
            ]

    if has_regex(text, [r"\btarsal joint\b", r"\bcommon calcanean tendon\b", r"\blumbosacral plexus\b", r"\bhindlimb\b", r"\bpulse palpation\b", r"\bcannulation\b"]):
        if "tarsal joint" in text:
            return [
                q(
                    "The tarsus is best described as:",
                    ["A composite joint made up of multiple articulations between the tibia, tarsal bones, and metatarsus", "A single simple hinge joint like the elbow", "A fibrous joint with no synovial component", "The muscular origin of the quadriceps"], 0,
                    "Correct. The tarsus is a composite region with multiple synovial articulations."
                ),
                q(
                    "Which structure forms the prominent point of the hock?",
                    ["Calcaneal tuber", "Greater trochanter", "Tibial tuberosity", "Accessory carpal bone"], 0,
                    "Correct. The calcaneal tuber forms the point of the hock."
                )
            ]
        if "common calcanean tendon" in text:
            return [
                q(
                    "The common calcanean tendon inserts on which structure?",
                    ["The calcaneal tuber", "The tibial tuberosity", "The greater trochanter", "The femoral condyle"], 0,
                    "Correct. The common calcanean tendon inserts on the calcaneal tuber."
                ),
                q(
                    "What is the major action of the common calcanean tendon?",
                    ["Extension of the tarsus", "Flexion of the stifle", "Adduction of the digits", "Retraction of the scapula"], 0,
                    "Correct. The common calcanean tendon extends the tarsus."
                )
            ]
        if "lumbosacral plexus" in text or "main nerves in the hindlimb" in text or "sensory innervation" in text:
            return [
                q(
                    "Which major nerve of the hindlimb is derived from the lumbosacral plexus and supplies the extensors of the stifle?",
                    ["Femoral nerve", "Radial nerve", "Median nerve", "Axillary nerve"], 0,
                    "Correct. The femoral nerve arises from the lumbosacral plexus and supplies the quadriceps."
                ),
                q(
                    "Damage to the sciatic nerve is most likely to affect which function?",
                    ["Distal hindlimb flexor and extensor function", "Forelimb elbow extension only", "Pupillary constriction", "Jaw closure"], 0,
                    "Correct. The sciatic nerve supplies much of the distal hindlimb."
                )
            ]
        return [
            q(
                "Which vessel is commonly palpated for a pulse in the distal hindlimb of large animals?",
                ["Dorsal pedal artery", "Brachial artery", "Lingual artery", "Facial vein"], 0,
                "Correct. The dorsal pedal artery is a common distal hindlimb pulse site."
            ),
            q(
                "Why is detailed hindlimb vascular anatomy clinically relevant?",
                ["It guides blood sampling, pulse palpation, and intravenous access", "It only matters for histology revision", "It replaces musculoskeletal examination", "It has no application in practice"], 0,
                "Correct. Vascular anatomy informs sampling, pulse palpation, and cannulation."
            )
        ]

    if has_regex(text, [r"\bequine distal limb\b", r"\bstay apparatus\b", r"\breciprocal apparatus\b", r"\bcarpal sheath\b", r"\bdigital sheath\b", r"\bpalmar digital\b", r"\bnerve blocks\b"]):
        if "stay apparatus" in text:
            return [
                q(
                    "What is the main function of the equine stay apparatus?",
                    ["Allow prolonged standing with reduced muscular effort", "Increase maximal galloping speed by shortening the stride", "Pump lymph from the thorax", "Prevent sweating during exercise"], 0,
                    "Correct. The stay apparatus allows horses to stand with minimal muscular effort."
                ),
                q(
                    "Which forelimb structure contributes importantly to the stay apparatus?",
                    ["Suspensory apparatus of the fetlock", "Patellar fibrocartilage only", "Retractor bulbi muscle", "Flexor carpi ulnaris tendon only"], 0,
                    "Correct. The suspensory apparatus contributes importantly to fetlock support in the stay apparatus."
                )
            ]
        if "reciprocal apparatus" in text:
            return [
                q(
                    "In the reciprocal apparatus, movement of the stifle is mechanically linked with movement of the:",
                    ["Hock", "Shoulder", "Elbow", "Atlanto-occipital joint"], 0,
                    "Correct. The reciprocal apparatus links stifle and hock movement."
                ),
                q(
                    "Which structure is part of the equine reciprocal apparatus?",
                    ["Peroneus tertius", "Supraspinatus tendon", "Interosseous muscle of the forelimb", "Nuchal ligament"], 0,
                    "Correct. Peroneus tertius is part of the reciprocal apparatus."
                )
            ]
        if "nerve block" in text or "nerves of the distal" in text:
            return [
                q(
                    "A palmar digital nerve block primarily desensitises structures in which region?",
                    ["The most distal part of the digit", "The shoulder region", "The stifle only", "The dorsal thoracic wall"], 0,
                    "Correct. Palmar digital blocks desensitise the distal digit."
                ),
                q(
                    "Why is precise knowledge of nerve location important in distal limb lameness work-up?",
                    ["It allows sequential diagnostic blocks to localise pain", "It removes the need for gait examination", "It guarantees imaging diagnosis", "It is only relevant after surgery"], 0,
                    "Correct. Accurate nerve blocks help localise the source of pain."
                )
            ]
        return [
            q(
                "What is the function of a digital tendon sheath?",
                ["Reduce friction as tendons glide over adjacent structures", "Generate synovial fluid for the stifle", "Anchor the scapula to the trunk", "Produce hoof horn"], 0,
                "Correct. Tendon sheaths reduce friction and support tendon gliding."
            ),
            q(
                "Which tendon lies on the palmar/plantar aspect of the equine distal limb?",
                ["Superficial digital flexor tendon", "Extensor carpi radialis tendon", "Triceps tendon", "Biceps brachii tendon"], 0,
                "Correct. The SDFT is a major palmar/plantar tendon of the equine distal limb."
            )
        ]

    if has_regex(text, [r"\bfluid therapy\b", r"\bcrystalloid\b", r"\bcolloid\b", r"\bacid-base\b", r"\bpotassium chloride\b", r"\bhypertonic\b", r"\bhypotonic\b"]):
        if "routes of administration" in text:
            return [
                q(
                    "Which route is most commonly used for rapid fluid resuscitation in small animals?",
                    ["Intravenous", "Topical", "Intra-articular", "Inhalational"], 0,
                    "Correct. Intravenous administration is the most common route for rapid fluid resuscitation."
                ),
                q(
                    "Which route may be useful when IV access is difficult and only modest fluid support is needed?",
                    ["Subcutaneous", "Intra-ocular", "Intra-tracheal", "Epidural"], 0,
                    "Correct. Subcutaneous fluids may be suitable for some stable patients needing modest support."
                )
            ]
        if "crystalloid" in text or "colloid" in text or "hypertonic" in text or "isotonic" in text or "hypotonic" in text:
            return [
                q(
                    "Which fluid type contains small solutes that readily distribute beyond the intravascular space?",
                    ["Crystalloid", "Colloid", "Whole blood only", "Packed red cells"], 0,
                    "Correct. Crystalloids distribute relatively freely through extracellular fluid compartments."
                ),
                q(
                    "What is a common indication for hypertonic saline?",
                    ["Rapid short-term plasma volume expansion in selected shock patients", "Routine maintenance in every patient", "Long-term sole therapy for dehydration at home", "Correction of hypernatraemia"], 0,
                    "Correct. Hypertonic saline is used for rapid intravascular expansion in selected cases."
                )
            ]
        if "complications" in text or "monitoring" in text:
            return [
                q(
                    "Which finding may indicate fluid overload during therapy?",
                    ["Increasing serous nasal discharge or chemosis with worsening respiratory signs", "Progressive skin tenting alone", "Rising packed cell volume from haemoconcentration", "Bradycardia from severe hypovolaemia"], 0,
                    "Correct. Signs of overhydration can include oedema, chemosis, and respiratory compromise."
                ),
                q(
                    "Which parameter is most useful when monitoring response to fluid therapy?",
                    ["Serial perfusion assessment and body weight alongside lab data", "Coat colour only", "Breed alone", "The size of the fluid bag"], 0,
                    "Correct. Monitoring requires serial assessment of perfusion, hydration, weight, and relevant lab values."
                )
            ]
        return [
            q(
                "Which acid-base disturbance is characterised by decreased blood bicarbonate?",
                ["Metabolic acidosis", "Metabolic alkalosis", "Respiratory acidosis only", "Respiratory alkalosis only"], 0,
                "Correct. Metabolic acidosis is characterised by decreased bicarbonate."
            ),
            q(
                "Why might potassium chloride supplementation be added to a fluid plan?",
                ["To correct or prevent clinically important hypokalaemia", "To treat hypercalcaemia directly", "To sterilise the fluid bag", "To increase colloid oncotic pressure"], 0,
                "Correct. Potassium supplementation is used to address hypokalaemia when appropriate."
            )
        ]

    if has_regex(text, [r"\bbovine distal limb\b", r"\bhoof\b", r"\bcorium\b", r"\bivra\b", r"\bdigit amputation\b"]):
        return [
            q(
                "Which tissue of the bovine foot is responsible for producing horn?",
                ["Corium", "Pleura", "Periosteum of the mandible", "Retina"], 0,
                "Correct. The corium is responsible for horn production."
            ),
            q(
                "Why is detailed distal limb anatomy important for routine bovine foot trimming?",
                ["It helps preserve functional weight-bearing surfaces and avoid iatrogenic damage", "It only matters during postmortem", "It removes the need to assess lameness", "It is relevant only in calves"], 0,
                "Correct. Hoof anatomy guides safe trimming and preservation of function."
            )
        ]

    if has_regex(text, [r"\blymphoid\b", r"\bthymus\b", r"\bspleen\b", r"\blymph nodes\b", r"\blymphadenitis\b", r"\blymphatic vessels\b"]):
        if "thymus" in text:
            return [
                q(
                    "What is the principal immune role of the thymus?",
                    ["T-cell maturation", "Antibody secretion into bile", "Platelet production", "Storage of iron"], 0,
                    "Correct. The thymus is the primary site of T-cell maturation."
                ),
                q(
                    "Marked thymic disease is most likely to impair which aspect of immunity?",
                    ["Cell-mediated immunity", "Only erythrocyte turnover", "Kidney filtration", "Surfactant production"], 0,
                    "Correct. Thymic pathology can impair T-cell mediated immunity."
                )
            ]
        if "spleen" in text:
            return [
                q(
                    "Which spleen function helps explain why splenic disease can alter blood cell handling?",
                    ["Filtration and removal of abnormal or aged blood cells", "Production of bile salts", "Regulation of aqueous humour", "Formation of hoof horn"], 0,
                    "Correct. The spleen filters blood and removes abnormal or aged cells."
                ),
                q(
                    "Splenic congestion is most directly related to which process?",
                    ["Abnormal accumulation of blood within the spleen", "Loss of myelin in peripheral nerves", "Urinary outflow obstruction", "Failure of alveolar inflation"], 0,
                    "Correct. Congestion refers to abnormal pooling of blood within the spleen."
                )
            ]
        return [
            q(
                "A markedly enlarged lymph node is most likely to reflect which general process?",
                ["Inflammation, immune stimulation, or neoplasia", "A primary tendon injury", "Pulmonary oedema", "Diabetes insipidus"], 0,
                "Correct. Lymph node enlargement commonly reflects inflammation, immune stimulation, or neoplasia."
            ),
            q(
                "Lymphadenitis means:",
                ["Inflammation of a lymph node", "Neoplasia of the spleen", "Loss of lymphatic drainage from the thorax only", "A congenital heart murmur"], 0,
                "Correct. Lymphadenitis is inflammation of a lymph node."
            )
        ]

    if "ovine abortion" in text:
        return [
            q(
                "Why must zoonotic risk be considered when investigating ovine abortion?",
                ["Some abortifacient agents in sheep can infect people", "Abortion outbreaks are never infectious", "Zoonotic risk applies only after lambing is finished", "It is relevant only to abattoir staff"], 0,
                "Correct. Several important causes of ovine abortion are zoonotic."
            ),
            q(
                "What is a key first step when investigating an abortion outbreak in sheep?",
                ["Collect an appropriate history and submit suitable fetal and placental material safely", "Immediately vaccinate the whole flock without sampling", "Assume nutrition is always the cause", "Cull unaffected ewes before examination"], 0,
                "Correct. Investigation starts with history, biosecurity, and appropriate sample collection."
            )
        ]

    if has_regex(text, [r"\bhyperthyroidism\b", r"\bhypothyroidism\b", r"\bhyperparathyroidism\b", r"\bpituitary pars intermedia dysfunction\b", r"\bacromegaly\b", r"\bdiabetes insipidus\b", r"\bparathyroid hormone-related peptide\b"]):
        if "hyperthyroidism" in text or "hypothyroidism" in text:
            return [
                q(
                    "Which species is classically affected by naturally occurring hyperthyroidism?",
                    ["Cats", "Dogs", "Horses", "Cattle"], 0,
                    "Correct. Naturally occurring hyperthyroidism is classically a disease of cats."
                ),
                q(
                    "Which clinical sign is more typical of hypothyroidism in dogs than hyperthyroidism in cats?",
                    ["Lethargy with weight gain", "Polyphagia with weight loss and tachycardia", "Marked hyperactivity", "Persistent systemic hypertension as the classic first sign"], 0,
                    "Correct. Canine hypothyroidism commonly causes lethargy and weight gain."
                )
            ]
        if "hyperparathyroidism" in text or "parathyroid" in text:
            return [
                q(
                    "Which biochemical abnormality is classically associated with primary hyperparathyroidism?",
                    ["Hypercalcaemia", "Severe hypoglycaemia", "Azotaemia without mineral disturbance only", "Hypernatraemia from water deprivation"], 0,
                    "Correct. Primary hyperparathyroidism classically causes hypercalcaemia."
                ),
                q(
                    "Secondary renal hyperparathyroidism develops mainly because chronic kidney disease causes:",
                    ["Phosphate retention and disturbed calcium-vitamin D balance", "Excess insulin secretion", "Direct adrenal necrosis", "Primary thyroid carcinoma"], 0,
                    "Correct. Renal disease disrupts phosphate and calcium-vitamin D homeostasis, driving secondary hyperparathyroidism."
                )
            ]
        return [
            q(
                "Which disorder in the horse is associated with pituitary pars intermedia dysfunction?",
                ["Hirsutism and endocrine dysregulation in older horses", "Acute severe regenerative anaemia", "Primary lower motor neuron disease", "Congenital patent ductus arteriosus"], 0,
                "Correct. PPID is associated with hirsutism and endocrine dysregulation in older horses."
            ),
            q(
                "What is the key difference between central and nephrogenic diabetes insipidus?",
                ["Central DI reflects deficient ADH production, whereas nephrogenic DI reflects renal resistance to ADH", "Central DI causes hyperinsulinaemia, nephrogenic DI causes hypocortisolaemia", "They are the same disorder with different names", "Nephrogenic DI is always caused by pituitary neoplasia"], 0,
                "Correct. Central DI is due to ADH deficiency, nephrogenic DI to renal unresponsiveness."
            )
        ]

    if has_regex(text, [r"\bdiabetes mellitus\b", r"\bhyperglycaemia\b", r"\bdiabetic ketoacidosis\b", r"\binsulin resistance\b"]):
        if "dka" in text or "diabetic ketoacidosis" in text:
            return [
                q(
                    "Which acid-base disturbance is commonly present in diabetic ketoacidosis?",
                    ["Metabolic acidosis", "Metabolic alkalosis", "Respiratory alkalosis only", "Respiratory acidosis only"], 0,
                    "Correct. Diabetic ketoacidosis classically causes metabolic acidosis."
                ),
                q(
                    "What is the immediate treatment priority in diabetic ketoacidosis besides insulin?",
                    ["Fluid and electrolyte stabilisation", "Routine dental scaling", "Withdrawal of all monitoring", "Immediate oral glucose loading"], 0,
                    "Correct. Stabilising fluids and electrolytes is a major early priority in DKA."
                )
            ]
        return [
            q(
                "Which finding strongly supports diabetes mellitus in a dog or cat?",
                ["Persistent hyperglycaemia with compatible clinical signs", "Isolated low albumin only", "A single bout of vomiting with normal glucose", "A normal urinalysis with no clinical signs"], 0,
                "Correct. Diagnosis relies on persistent hyperglycaemia together with compatible signs and supporting findings."
            ),
            q(
                "Which complication is a recognised concern in poorly controlled diabetes mellitus?",
                ["Diabetic ketoacidosis", "Mitral valve dysplasia", "Guttural pouch mycosis", "Flea allergy dermatitis"], 0,
                "Correct. Diabetic ketoacidosis is a major complication of poorly controlled diabetes mellitus."
            )
        ]

    if has_regex(text, [r"\bauscultation\b", r"\bmurmur\b", r"\bequine cardiology\b", r"\bcardiac function\b"]) and "horse" in text:
        return [
            q(
                "What is the value of a methodical cardiac auscultation in the horse?",
                ["It helps identify rhythm abnormalities, murmurs, and the likely timing or location of lesions", "It replaces echocardiography in every case", "It diagnoses all arrhythmias without ECG", "It is only useful after exercise testing"], 0,
                "Correct. Careful auscultation helps characterise rhythm and murmurs and guides further work-up."
            ),
            q(
                "Which investigation is most useful when a murmur needs structural cardiac assessment?",
                ["Echocardiography", "Faecal flotation", "Otoscopy", "Schirmer tear testing"], 0,
                "Correct. Echocardiography is the main tool for structural assessment of murmurs."
            )
        ]

    # Verb-driven fallback, but still direct and not importance-based.
    lowered = ilo.lower()
    if lowered.startswith("define "):
        return [
            q(
                f"Which definition best matches {topic[:1].lower() + topic[1:]}?",
                [f"The option that correctly defines {topic[:1].lower() + topic[1:]}", "A definition of a different topic entirely", "An unrelated clinical sign rather than a definition", "A treatment plan instead of a definition"],
                0,
                f"Correct. The right answer is the accurate definition of {topic[:1].lower() + topic[1:]}."
            ),
            q(
                f"Which statement would be incorrect when defining {topic[:1].lower() + topic[1:]}?",
                ["A statement that confuses it with a different condition or process", f"A statement that correctly defines {topic[:1].lower() + topic[1:]}", "A definition that separates the term from similar concepts", "An explanation consistent with the accepted meaning of the term"],
                0,
                f"Correct. Confusing the term with a different process would be incorrect."
            )
        ]

    if any(lowered.startswith(v) for v in ["explain ", "describe ", "outline ", "summarise ", "briefly explain ", "briefly describe "]):
        return [
            q(
                f"Which statement about {topic[:1].lower() + topic[1:]} is most accurate?",
                [f"The option that correctly describes the main mechanism or clinical meaning of {topic[:1].lower() + topic[1:]}", "A statement that contradicts the underlying process", "An answer taken from an unrelated body system", "A statement that ignores the central concept being asked about"],
                0,
                f"Correct. The best answer is the one that accurately explains {topic[:1].lower() + topic[1:]}."
            ),
            q(
                f"Which option best matches accepted knowledge of {topic[:1].lower() + topic[1:]}?",
                [f"The option that correctly explains {topic[:1].lower() + topic[1:]} in clinical or scientific terms", "A misconception about the topic", "A management step unrelated to the question asked", "A definition from a different subject area"],
                0,
                f"Correct. The correct option is the one that matches the topic accurately."
            )
        ]

    if any(lowered.startswith(v) for v in ["identify ", "list ", "name ", "recognise ", "state "]):
        return [
            q(
                f"Which option is correctly associated with {topic[:1].lower() + topic[1:]}?",
                [f"The option that genuinely belongs with {topic[:1].lower() + topic[1:]}", "An unrelated distractor from another topic", "A term that directly contradicts the ILO", "A choice with no subject relevance"],
                0,
                f"Correct. The right answer is the one actually associated with {topic[:1].lower() + topic[1:]}."
            ),
            q(
                f"Which answer would belong on a correct list for {topic[:1].lower() + topic[1:]}?",
                [f"A real example that belongs in the set being asked about for {topic[:1].lower() + topic[1:]}", "An example from a different subject area", "A term that is unrelated to the topic", "A management step with no connection to the topic"],
                0,
                f"Correct. The right answer is a true example linked to the ILO topic."
            )
        ]

    return generic_pair(topic)


def main():
    updated_entries = 0
    updated_files = 0
    force_titles = {
        "Hindlimb 1",
        "Equine Foot",
        "Further Clinical Skills 1",
        "Small Animal Lower Respiratory Tract Surgery",
        "Dentistry 1: Fundamentals - Part A and B",
        "The Dull Donkey",
        "The Poorly Kitten",
        "Equine Sedation and Anaesthesia in the Field",
        "Drug Resistance and Sustainable Parasite Control in Veterinary Medicine",
        "Where There's Livestock, There's Dead Stock",
        "Endocrine System Pathology 1",
        "How do you prepare animals for anaesthesia?",
        "Professionalism: Health and Safety 1",
        "Sutures and Suture Patterns",
        "Local and Regional Anaesthesia",
        "Diagnostic Cytology",
        "Functional Neuroanatomy and the Neurological Examination",
        "Antibacterials 1: Key Principles and Beta lactam Drugs",
        "Equine Clinical Examination",
        "Travelling dogs and global diseases",
        "Clinical and Professional Reasoning : Formulating Differential Diagnoses",
        "Understanding Renal Pathology - Part A",
        "Understanding Renal Pathology - Part B",
        "Approach to Chronic Kidney Disease - Part A",
        "Equine Breeding - Part A",
        "Mental Wellbeing: Further tools to help yourself and others",
        "Oncology 2: Surgical Treatment Options",
        "Review and Refresh: Urinary teaching",
        "Dentistry 3: SA Extractions and Surgical Treatment Options",
        "Dental diseases in rabbits and small herbivores",
        "Overview of the Musculoskeletal System 2",
        "Basic Suturing Skills",
        "General Pathology - cell and tissue responses 1",
        "Describe the manifestations of lymphoma and leukaemia in dogs and cats with consideration to other common differentials for these presentations",
        "Dentistry Step by Step case seminar",
        "Professionalism: Health and Safety 2",
        "Anaesthesia and the Environment",
        "Introduction to Poisoning",
        "The Condemned Cow",
        "Bovine clinical examination",
        "Antibacterials 3 : Drugs Interfering with Metabolism and DNA",
        "Lifecycles and epidemiology of key veterinary parasites",
        "Anthelmintics 1",
        "First Principles of Skin Surgery",
        "How can you help with CPCR During Placements?",
        "Help! It's a Behaviour Case (Equine)",
        "Bovine Reproduction 1. Bovine Fertility Introduction and Examination",
        "Farm animal welfare assessment case seminar",
        "Endocrine 3: Canine Hypoadrenocorticism",
        "Equine Breeding - Part B",
        "Professionalism: Equality, Diversity and Inclusion and the Veterinary Team",
        "Approach to Acute Kidney Injury",
        "Urinary Diseases of Farm Animals",
        "Cardiology 2: Acquired Cardiac Disease Pathology 1",
        "Planning your career and preparing applications",
        "Cardiology 7: Antiarrhythmic Therapy - Part A",
        "Cardiology 7: Antiarrhythmic Therapy - Part B",
        "Dentistry 5: Feline Dentistry",
        "Dentistry 2",
        "The Dyspnoeic Cat",
        "Pharmacology of Injectable and Inhalational Anaesthetics 1",
        "Introduction to Wound Management",
        "How do you Monitor General Anaesthesia? Part A",
        "How do you monitor general anaesthesia? Part B",
        "Farm Animal Sedation and Local Anaesthesia",
        "Further Clinical Skills 2",
        "The Lucky Cat",
        "Animal by-products",
        "Meat Cuts",
        "Antiprotozoals",
        "Professionalism: Health and Safety 3",
        "Descriptive Pathology",
        "Oncology 1: Approach to Cancer Diagnosis - Part B",
        "Oncology 3: Medical Treatment Options",
        "Antibacterials 2 : Drugs Interfering with Protein Synthesis",
        "Sheep: Infectious Disease of the Feet",
        "Approach to common feline infectious diseases",
        "Hygiene of Eggs",
        "Ectoparasiticides",
        "Anthelmintics 2",
        "Sustainable Control of Small Animal Endo- and Ectoparasites Case Seminar",
        "Scientific Assessment of Welfare 1",
        "Reproduction in SA Practice - Part A",
        "Digital Professionalism and GDPR",
        "Feedback in the Clinical Environment",
        "Bovine Reproduction 7. Herd Fertility",
        "Small Animal Reproduction Case Seminar",
        "Bovine Udder Health 2",
        "Bovine Udder Health 3",
        "Describe cost pricing for services or goods and how this relates to value pricing and competitor pricing",
        "SA Endocrine and Splenic Surgery",
        "Cardiology 1: Myocardial hypertrophy and congenital cardiac disease pathology",
        "Cardiology 4: Treatment of Heart Disease",
        "Respiratory system pathology 1",
        "Equine Dentistry 1",
        "Equine Dentistry 2",
        "SA Respiratory Medicine 3: How to Approach the Dyspnoeic Patient - Part B",
    }
    for path in BANK_FILES:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        changed = False
        for entry in data:
            prompts = [quiz.get("prompt", "") for quiz in entry.get("quiz", [])]
            prompt_blob = " ".join(prompts)
            source_text = f"{entry.get('title','')} {entry.get('ilo','')}".lower()
            if (
                entry.get("title", "") in force_titles
                or
                any(is_bad_prompt(prompt) for prompt in prompts)
                or placeholder_options_present(entry.get("quiz", []))
                or "care options with an owner" in prompt_blob.lower()
                or "what is a major advantage of ct over radiography in complex anatomical regions?" in prompt_blob.lower()
                or re.search(r"\bvaccin|\bbsava\b|\bwsava\b|\bupper respiratory tract\b|\burt\b|\bequine upper respiratory\b", source_text, re.I)
            ):
                entry["quiz"] = make_quiz(entry)
                updated_entries += 1
                changed = True
        if changed:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
            updated_files += 1
    print(f"Updated {updated_entries} entries across {updated_files} files.")


if __name__ == "__main__":
    main()
