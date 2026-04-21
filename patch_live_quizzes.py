import json
from pathlib import Path

ROOT = Path(r"C:\Users\jamie\Documents\New project")
DATA_JSON = ROOT / "ilos-data.json"
DATA_JS = ROOT / "ilos-data.js"
FORCE_REFRESH_TITLES = {
    "Approach to Chronic Kidney Disease - Part A",
    "SA Male Neutering",
    "Farm animal welfare assessment case seminar",
    "Oncology 2: Surgical Treatment Options",
    "The Lame Pup",
    "Clinical Reasoning Case",
    "Bovine Distal Limb",
    "Drugs and the law",
    "Equine Respiratory 2: Disorders of the URT - Part A",
    "Clinical Pathology: Approach to the PUPD Patient - Part A",
    "Clinical Pathology: Approach to the PUPD Patient - Part B",
    "Clinical Pathology : Applied Discussion Session",
    "Growth and Development in Farm Animals",
    "Meat Cuts",
    "Food Animal Public Health",
    "Overview of Abattoir Processes",
    "Abattoir Layout and Operation",
    "Professionalism: Health and Safety 3",
    "Cardiology 3: Acquired Cardiac Disease Pathology 2",
    "Cardiology 4: Treatment of Heart Disease",
    "Cardiology 8: Congenital Cardiac Disease",
    "Cardiology: Small Animal Cardiology Case Seminar",
    "Mobility Matters",
    "Functional Neuroanatomy and the Neurological Examination",
    "Equine Distal Limb",
    "The Squinting Guinea Pig",
    "Production Animal Therapeutics",
    "Veterinary Medicine and Disease Surveillance 1",
    "Equine Clinical Examination",
    "The Wobbly Dog",
    "Notifiable Diseases: Scrapie / BSE",
    "Calculations",
    "Food Safety and Public Health: Bees and Honey",
    "The Poorly Kitten",
    "Bovine Udder Health 2",
    "Bovine Udder Health Case Seminar",
    "Equine Oncology",
    "Urinary Pathology Case Seminar",
    "Overview of the Lymphatic System",
    "Overview of the Musculoskeletal System 2",
    "The Fitting Dog",
}


def q(prompt, options, correct=0, feedback=None):
    return {
        "prompt": prompt,
        "options": options,
        "correctIndex": correct,
        "correctFeedback": feedback or f"Correct. {options[correct]}",
    }


def choose_variant(key, variants):
    if not variants:
        raise ValueError("variants must not be empty")
    idx = sum(ord(ch) for ch in key) % len(variants)
    return variants[idx]


BAD_MARKERS = [
    "unrelated",
    "in practice in practice",
    "A real example that belongs",
    "A term that is unrelated",
    "A choice with no subject relevance",
    "A precise definition that distinguishes",
    "A definition of a different topic entirely",
    "An unrelated clinical sign rather than a definition",
    "A treatment plan instead of a definition",
    "A statement that confuses it with a different condition or process",
    "An explanation consistent with the accepted meaning of the term",
    "A definition that separates the term from similar concepts",
    "Which statement would be incorrect when defining",
    "What is the value of knowing",
    "What best explains why",
    "Which option is correctly associated with",
    "Which answer would belong on a correct list for",
    "safest revision approach when the source wording is incomplete",
    "What should still drive quiz focus",
    "When approaching a reproductive case",
    "Which step is essential before dental extraction",
    "What is the value of a prioritised differential diagnosis list",
    "Which finding is most consistent with pericardial effusion causing cardiac tamponade",
    "Why is timing relative to the oestrous cycle important",
    "What is the value of objective descriptive pathology",
    "What is the value of a methodical clinical examination",
    "Which technique is commonly used for pregnancy detection in sheep?",
    "What is the value of a prioritised differential diagnosis list in a complex case?",
    "Which step is essential before dental extraction or treatment planning?",
    "Which finding is most consistent with pericardial effusion causing cardiac tamponade?",
    "Why is timing relative to the oestrous cycle important in reproductive examination?",
    "What is the main function of surveillance systems in animal health?",
    "Which finding is most strongly associated with vestibular dysfunction?",
    "The brachial plexus primarily supplies nerves to the:",
    "Which feature most strongly supports a forebrain seizure disorder?",
    "Which element is essential for valid owner decision-making about care options?",
    "When prescribing in food animals, what is a key legal check before treatment?",
    "Which statement best distinguishes nociception from pain?",
    "Which item belongs on a clinical problem list rather than the differential diagnosis list?",
    "What is the best first step when approaching a new clinical reasoning case?",
    "Which structure is part of the equine upper respiratory tract?",
    "Which bone cell is primarily responsible for bone resorption?",
    "Which of these is a defining feature of a synovial joint?",
    "Which clinical sign is classically associated with anaemia?",
    "Which distribution is classically associated with bronchopneumonia?",
    "A key aim of premedication is to:",
    "Which option is most directly relevant to",
    "Which fact would be most useful when answering a question on",
]


def bad_quiz(item):
    text = json.dumps(item.get("quiz", []), ensure_ascii=False).lower()
    return any(marker.lower() in text for marker in BAD_MARKERS)


def clean(text):
    return (text or "").replace("â€™", "'").replace("’", "'").strip()


def gen_missing_from_title(title):
    lower = title.lower()
    if "diagnostic" in lower:
        return [
            q(
                "Which finding would increase confidence that a diagnostic test is useful as a screening test?",
                [
                    "High sensitivity",
                    "Low sensitivity but very high cost",
                    "Ability to diagnose only end-stage disease",
                    "Positive results in all healthy animals",
                ],
                0,
                "Correct. Screening tests are generally valued for high sensitivity so cases are less likely to be missed.",
            ),
            q(
                "Which pair of terms describes a test's ability to correctly identify diseased and non-diseased animals?",
                [
                    "Sensitivity and specificity",
                    "Prevalence and incidence",
                    "Positive culture and Gram stain",
                    "Acuteness and chronicity",
                ],
                0,
                "Correct. Sensitivity and specificity describe test performance in diseased and non-diseased populations.",
            ),
        ]
    if "skin surgery" in lower:
        return [
            q(
                "What is a key principle when planning a simple skin incision?",
                [
                    "Place the incision where tension can be managed and blood supply preserved",
                    "Cut across tension lines whenever possible",
                    "Make the wound edges as irregular as possible",
                    "Avoid clipping the surrounding hair",
                ],
                0,
                "Correct. Incision planning should consider tension and vascular supply.",
            ),
            q(
                "What is the main purpose of undermining skin adjacent to a wound?",
                [
                    "To reduce wound tension and aid apposition",
                    "To destroy the subdermal plexus",
                    "To replace the need for sutures",
                    "To prevent all scar formation",
                ],
                0,
                "Correct. Undermining can reduce tension and allow closure with less strain.",
            ),
        ]
    if "complement" in lower:
        return [
            q(
                "Which is a major effector function of the complement system?",
                [
                    "Opsonisation of pathogens to aid phagocytosis",
                    "Direct synthesis of immunoglobulin by neutrophils",
                    "Conversion of B cells into erythrocytes",
                    "Suppression of all inflammation",
                ],
                0,
                "Correct. Complement helps tag pathogens for phagocytosis and supports immune defence.",
            ),
            q(
                "Which complement component is central to all three complement activation pathways?",
                ["C3", "IgM", "MHC II", "IL-2"],
                0,
                "Correct. The pathways converge on C3 activation.",
            ),
        ]
    return [
        q(
            f"Which topic is most likely to be central to the session '{title}'?",
            [title, "An unrelated musculoskeletal lesion", "A random toxicology antidote", "A cardiac murmur grading system"],
            0,
            "Correct. The quiz should stay anchored to the session title when no specific ILO text is available.",
        ),
        q(
            f"Which revision focus best matches '{title}'?",
            [title, "A different block entirely", "Only memorising the week number", "Ignoring the session subject matter"],
            0,
            "Correct. Revision should still focus on the actual session subject.",
        ),
    ]


def make_quiz(item):
    title = clean(item.get("title", ""))
    ilo = clean(item.get("ilo", ""))
    lower = ilo.lower()
    title_lower = title.lower()

    if "missing ilo" in lower:
        return gen_missing_from_title(title)

    if title_lower == "overview of the musculoskeletal system 2":
        if "belly, origin, insertion, and head" in lower:
            return [
                q(
                    "In muscle anatomy, what does the term origin usually refer to?",
                    ["The more fixed attachment point of a muscle", "The fleshy central part of a muscle", "The nerve supplying the muscle", "The tendon crossing the distal joint"],
                    0,
                    "Correct. The origin is usually the relatively fixed attachment of a muscle.",
                ),
                q(
                    "What is meant by the belly of a muscle?",
                    ["The fleshy contractile part between its attachments", "The bony prominence where it inserts", "The fibrous sheath of a tendon only", "The sensory receptor inside a joint capsule"],
                    0,
                    "Correct. The belly is the main fleshy contractile portion of a muscle.",
                ),
            ]
        if "histological anatomy of tendons and ligaments" in lower:
            return [
                q(
                    "Which fibre type predominates in normal tendon and ligament extracellular matrix?",
                    ["Type I collagen", "Type II collagen", "Elastic cartilage fibres", "Reticular fibres only"],
                    0,
                    "Correct. Tendons and ligaments are composed predominantly of type I collagen.",
                ),
                q(
                    "How are collagen fibres typically arranged in a healthy tendon?",
                    ["In dense parallel bundles aligned with tensile load", "As random sheets like adipose tissue", "In concentric lamellae like bone", "In alveolar sacs around capillaries"],
                    0,
                    "Correct. Tendon collagen is arranged in parallel bundles to resist tensile force.",
                ),
            ]
        if "poorly vascularized" in lower or "slow to heal" in lower:
            return [
                q(
                    "Why do tendons generally heal slowly after injury?",
                    ["They have relatively poor vascular supply and low cellularity", "They contain no collagen", "They regenerate as quickly as liver tissue", "They are supplied only by cerebrospinal fluid"],
                    0,
                    "Correct. Limited blood supply and low cellularity contribute to slow tendon healing.",
                ),
                q(
                    "What is one clinical consequence of poor tendon vascularity?",
                    ["Prolonged healing time and higher risk of persistent dysfunction", "Instant mineralisation after injury", "No inflammatory response at all", "Guaranteed complete regeneration without scar tissue"],
                    0,
                    "Correct. Poor vascularity contributes to prolonged healing and less robust repair.",
                ),
            ]
        if "protected from friction and damage" in lower:
            return [
                q(
                    "Which structure commonly reduces friction where a tendon changes direction around a prominence?",
                    ["Synovial tendon sheath", "Cortical bone", "Motor end plate", "Lymph node"],
                    0,
                    "Correct. Synovial tendon sheaths reduce friction around tendons.",
                ),
                q(
                    "What is the function of a bursa near a tendon?",
                    ["To reduce friction between moving structures", "To increase tension in the tendon", "To provide direct motor innervation", "To resorb mineralised bone"],
                    0,
                    "Correct. Bursae help reduce friction between tendons and adjacent structures.",
                ),
            ]
        if "histology of skeletal muscle" in lower:
            return [
                q(
                    "Skeletal muscle fibres are best described as what type of cell?",
                    ["Long multinucleate striated cells", "Simple cuboidal cells", "Uninucleate smooth cells only", "Non-contractile fibrocytes"],
                    0,
                    "Correct. Skeletal muscle fibres are long, striated, multinucleate cells.",
                ),
                q(
                    "What produces the striated appearance of skeletal muscle on histology?",
                    ["Ordered arrangement of actin and myosin into sarcomeres", "Accumulation of synovial fluid", "Random collagen deposition", "Stacks of transitional epithelium"],
                    0,
                    "Correct. Striations reflect the regular sarcomere arrangement of contractile proteins.",
                ),
            ]
        if "motor unit" in lower:
            return [
                q(
                    "What is a motor unit?",
                    ["A motor neuron and all the muscle fibres it innervates", "A single sarcomere and its tendon", "A muscle spindle and its sensory neuron", "A neuromuscular junction and one osteoblast"],
                    0,
                    "Correct. A motor unit consists of one motor neuron and all the muscle fibres supplied by it.",
                ),
                q(
                    "Why do muscles used for precise movement often have small motor units?",
                    ["Each motor neuron supplies fewer fibres, allowing finer control", "They generate no force", "They contain only smooth muscle", "They lack neuromuscular junctions"],
                    0,
                    "Correct. Small motor units permit finer gradation of force and more precise movement.",
                ),
            ]
        if "muscle spindles and golgi tendon organs" in lower:
            return [
                q(
                    "Which receptor detects muscle stretch and changes in muscle length?",
                    ["Muscle spindle", "Golgi tendon organ", "Pacinian corpuscle in bone", "Lymphatic lacuna"],
                    0,
                    "Correct. Muscle spindles detect stretch and changes in muscle length.",
                ),
                q(
                    "Golgi tendon organs are most important for monitoring what?",
                    ["Tension generated within the tendon", "Blood flow through bone marrow", "Temperature of the muscle belly", "Synovial fluid viscosity"],
                    0,
                    "Correct. Golgi tendon organs detect tension within the musculotendinous unit.",
                ),
            ]

    if title_lower == "the fitting dog":
        if "organisation of the nervous system" in lower:
            return [
                q(
                    "Which structure belongs to the peripheral nervous system rather than the central nervous system?",
                    ["Peripheral nerve", "Cerebral cortex", "Thalamus", "Cerebellar nuclei"],
                    0,
                    "Correct. Peripheral nerves are part of the PNS, while the others are CNS structures.",
                ),
                q(
                    "What does an afferent pathway carry?",
                    ["Sensory information toward the central nervous system", "Motor output from muscle to tendon", "Only parasympathetic output to glands", "Blood away from the brain"],
                    0,
                    "Correct. Afferent pathways carry sensory information toward the CNS.",
                ),
            ]
        if "define the term" in lower and "synapse" in lower:
            return [
                q(
                    "What is a synapse?",
                    ["The junction where one neuron communicates with another cell", "A bundle of spinal nerve roots", "A sheath around a peripheral nerve", "A connective tissue layer around muscle fascicles"],
                    0,
                    "Correct. A synapse is the specialised junction for signalling between cells.",
                ),
                q(
                    "Which event commonly occurs at a chemical synapse?",
                    ["Neurotransmitter release from the presynaptic terminal", "Formation of osteoid", "Direct production of cerebrospinal fluid", "Conversion of tendon into cartilage"],
                    0,
                    "Correct. Chemical synapses transmit signals by neurotransmitter release.",
                ),
            ]
        if "major neurotransmitters" in lower:
            return [
                q(
                    "Which neurotransmitter is the main excitatory transmitter at the skeletal neuromuscular junction?",
                    ["Acetylcholine", "Dopamine", "GABA", "Histamine"],
                    0,
                    "Correct. Acetylcholine is the transmitter used at the skeletal neuromuscular junction.",
                ),
                q(
                    "Which neurotransmitter is a major inhibitory neurotransmitter in the central nervous system?",
                    ["GABA", "Acetylcholine", "Noradrenaline", "Thyroxine"],
                    0,
                    "Correct. GABA is one of the major inhibitory neurotransmitters in the CNS.",
                ),
            ]
        if "define the term" in lower and "cerebral cortex" in lower:
            return [
                q(
                    "What is the cerebral cortex?",
                    ["The outer grey matter layer of the cerebrum", "The white matter of the spinal cord", "The membrane surrounding peripheral nerves", "The ventricular lining of the brainstem"],
                    0,
                    "Correct. The cerebral cortex is the superficial grey matter of the cerebrum.",
                ),
                q(
                    "Why is the cerebral cortex clinically important in neurology?",
                    ["It is involved in higher functions such as behaviour, perception, and voluntary movement", "It controls hoof horn growth", "It is unrelated to seizure generation", "It is the main site of CSF production"],
                    0,
                    "Correct. The cerebral cortex is important in cognition, behaviour, sensation, and voluntary motor function.",
                ),
            ]
        if "cerebral cortex is divided into functional areas" in lower:
            return [
                q(
                    "Which cortical area is primarily associated with voluntary movement initiation?",
                    ["Motor cortex", "Visual cortex", "Auditory cortex", "Olfactory bulb"],
                    0,
                    "Correct. The motor cortex is primarily involved in initiating voluntary movement.",
                ),
                q(
                    "Damage to the visual cortex would most directly affect which function?",
                    ["Processing of visual information", "Patellar reflexes", "Renal concentrating ability", "Peripheral nerve myelination"],
                    0,
                    "Correct. The visual cortex processes visual input.",
                ),
            ]
        if "mental status can be described" in lower or "assessment of mental status" in lower:
            return [
                q(
                    "Which term best describes a patient that is awake but less responsive than normal on neurological examination?",
                    ["Depressed", "Comatose", "Tetraparetic", "Hypermetric"],
                    0,
                    "Correct. A depressed patient is awake but has reduced responsiveness.",
                ),
                q(
                    "Why is mental status assessment important in a neurological examination?",
                    ["It helps localise disease, especially within the forebrain or brainstem", "It is relevant only after sedation", "It replaces gait assessment", "It is useful only in spinal disease"],
                    0,
                    "Correct. Abnormal mental status can be an important localisation clue in neurological disease.",
                ),
            ]
        if "cerebellum lesions" in lower:
            return [
                q(
                    "Which sign is classically associated with a cerebellar lesion?",
                    ["Hypermetria", "Circling toward the lesion with behavioural change only", "Flaccid tail paralysis", "Loss of smell only"],
                    0,
                    "Correct. Hypermetria is a classic sign of cerebellar dysfunction.",
                ),
                q(
                    "How does cerebellar ataxia typically differ from vestibular ataxia?",
                    ["Cerebellar ataxia often includes hypermetria and intention tremor without loss of strength", "It primarily causes profound paresis in all limbs", "It only affects cranial nerves I and II", "It causes urinary obstruction"],
                    0,
                    "Correct. Cerebellar dysfunction commonly causes hypermetria and intention tremor without true weakness.",
                ),
            ]
        if "cerebrospinal fluid samples may be taken" in lower:
            return [
                q(
                    "Why might cerebrospinal fluid be sampled in a neurology case?",
                    ["To investigate inflammatory, infectious, or neoplastic disease affecting the CNS", "To diagnose orthopaedic lameness", "To measure blood glucose directly", "To replace imaging in every case"],
                    0,
                    "Correct. CSF is sampled to help investigate diseases affecting the central nervous system.",
                ),
                q(
                    "CSF analysis is most relevant to which body system?",
                    ["Central nervous system", "Endocrine pancreas", "Distal limb fascia", "Gastrointestinal lumen only"],
                    0,
                    "Correct. CSF analysis is used for diseases affecting the brain, spinal cord, and meninges.",
                ),
            ]
        if "toxoplasma gondii" in lower or "neospora caninum" in lower:
            return [
                q(
                    "Which protozoal pathogen is a recognised cause of neuromuscular disease in dogs and can also infect cats?",
                    ["Neospora caninum", "Babesia canis", "Giardia duodenalis", "Tritrichomonas foetus"],
                    0,
                    "Correct. Neospora caninum is a recognised cause of neuromuscular disease in dogs.",
                ),
                q(
                    "Why is Toxoplasma gondii of particular zoonotic importance?",
                    ["It can infect humans, including vulnerable groups such as pregnant or immunocompromised people", "It is restricted to sheep only", "It affects only the peripheral nervous system of dogs", "It has no public health significance"],
                    0,
                    "Correct. Toxoplasma gondii is an important zoonotic pathogen.",
                ),
            ]
        if "laboratory tests" in lower and "neurology case" in lower:
            return [
                q(
                    "Which minimum database is commonly useful early in a neurology case to look for extracranial disease?",
                    ["Haematology, biochemistry, and urinalysis", "Faecal flotation only", "Milk culture", "Intradermal skin testing only"],
                    0,
                    "Correct. A minimum database helps identify metabolic or systemic causes of neurological signs.",
                ),
                q(
                    "Which additional laboratory test may be relevant when infectious or inflammatory neurological disease is suspected?",
                    ["Serology or PCR for specific infectious agents", "Hip scoring", "Serum fructosamine only in every case", "Only bile acids"],
                    0,
                    "Correct. Infectious disease testing may be added where indicated in neurological cases.",
                ),
            ]
        if "control of skeletal, smooth and cardiac muscle" in lower:
            return [
                q(
                    "Which muscle type is under normal voluntary somatic control?",
                    ["Skeletal muscle", "Cardiac muscle", "Visceral smooth muscle", "Myoepithelial cells only"],
                    0,
                    "Correct. Skeletal muscle is under voluntary somatic control.",
                ),
                q(
                    "How does cardiac muscle differ from skeletal muscle in control?",
                    ["It is myogenic and modulated by autonomic input rather than voluntary somatic control", "It requires conscious motor neuron input for each beat", "It has no electrical coupling between cells", "It cannot contract rhythmically on its own"],
                    0,
                    "Correct. Cardiac muscle is myogenic and modulated by autonomic nerves.",
                ),
            ]
        if "autonomic reflex arc" in lower and "somatic reflex arc" in lower:
            return [
                q(
                    "What is a key difference between a somatic and autonomic reflex arc?",
                    ["Autonomic efferent pathways use a two-neuron chain, while somatic efferents use a single motor neuron", "Somatic reflexes have no sensory receptor", "Autonomic reflexes never involve the CNS", "Somatic reflexes only occur in the heart"],
                    0,
                    "Correct. Somatic efferents typically use one motor neuron, while autonomic pathways use pre- and post-ganglionic neurons.",
                ),
                q(
                    "Which effector is typical of an autonomic reflex rather than a somatic reflex?",
                    ["Smooth muscle in a viscus", "Quadriceps muscle fibre", "Triceps brachii only", "Flexor tendon"],
                    0,
                    "Correct. Autonomic reflexes act on smooth muscle, cardiac muscle, and glands.",
                ),
            ]
        if "stretch reflex" in lower:
            return [
                q(
                    "Which receptor initiates the stretch reflex?",
                    ["Muscle spindle", "Golgi tendon organ", "Pacinian corpuscle", "Nociceptor in skin only"],
                    0,
                    "Correct. The stretch reflex is initiated by the muscle spindle.",
                ),
                q(
                    "How does the stretch reflex help maintain posture?",
                    ["It causes contraction of a stretched muscle to resist unexpected lengthening", "It inhibits all extensor tone", "It abolishes spinal reflexes during standing", "It works only during sleep"],
                    0,
                    "Correct. The stretch reflex helps maintain tone and posture by opposing sudden stretch.",
                ),
            ]
        if "neuromuscular junction" in lower:
            return [
                q(
                    "Which neurotransmitter is released at the neuromuscular junction of skeletal muscle?",
                    ["Acetylcholine", "GABA", "Dopamine", "Serotonin"],
                    0,
                    "Correct. Acetylcholine is released at the skeletal neuromuscular junction.",
                ),
                q(
                    "What happens first on the muscle side when acetylcholine binds at the neuromuscular junction?",
                    ["Depolarisation of the motor end plate", "Immediate actin degradation", "Loss of all calcium from the sarcoplasm", "Formation of a myelin sheath"],
                    0,
                    "Correct. Acetylcholine binding depolarises the motor end plate and initiates muscle excitation.",
                ),
            ]
        if "observation" in lower and "neurological exam" in lower:
            return [
                q(
                    "Which finding can be detected during the observation phase of a neurological examination before hands-on testing begins?",
                    ["Circling and abnormal posture", "Loss of menace response after ophthalmoscopy only", "CSF protein concentration", "Serum bile acid concentration"],
                    0,
                    "Correct. Observation can identify gait, posture, mentation, circling, and other obvious neurological abnormalities.",
                ),
                q(
                    "Why is careful observation important at the start of the neurological examination?",
                    ["It can localise disease and shape the rest of the examination before handling changes the animal's behaviour", "It is less useful than random restraint", "It matters only after sedation", "It replaces cranial nerve assessment entirely"],
                    0,
                    "Correct. Careful early observation provides localisation clues before the animal is altered by handling.",
                ),
            ]

    if lower == "describe the gross and microscopic anatomy of the urinary system":
        return [
            q(
                "Which structure contains the glomerulus, proximal tubule, loop of Henle, and distal tubule?",
                ["Nephron", "Renal pelvis", "Ureter", "Trigone"],
                0,
                "Correct. The nephron is the functional microscopic unit of the kidney.",
            ),
            q(
                "Which epithelial lining is most characteristic of the urinary bladder and proximal urethra?",
                ["Transitional epithelium (urothelium)", "Simple squamous epithelium", "Stratified keratinised squamous epithelium", "Pseudostratified ciliated epithelium"],
                0,
                "Correct. Urothelium allows distension while maintaining a barrier.",
            ),
        ]

    if "nephron works" in lower:
        return [
            q(
                "Which nephron segment is primarily responsible for filtration of plasma?",
                ["Renal corpuscle", "Loop of Henle", "Collecting duct", "Renal pelvis"],
                0,
                "Correct. Filtration occurs at the glomerulus within the renal corpuscle.",
            ),
            q(
                "What is the main role of the loop of Henle in urine formation?",
                ["Generation of the medullary concentration gradient", "Storage of urine before voiding", "Secretion of renin into the renal pelvis", "Formation of erythropoietin in the cortex"],
                0,
                "Correct. The loop of Henle helps establish the gradient needed to concentrate urine.",
            ),
        ]

    if "renin angiotensin" in lower:
        return [
            q(
                "What stimulates renin release from the juxtaglomerular apparatus?",
                ["Reduced renal perfusion pressure", "Increased atrial stretch", "Hyperglycaemia alone", "Increased bladder pressure"],
                0,
                "Correct. Decreased renal perfusion is a major trigger for renin release.",
            ),
            q(
                "Which hormone directly increases sodium reabsorption in the distal nephron in the RAAS pathway?",
                ["Aldosterone", "Insulin", "Thyroxine", "Prolactin"],
                0,
                "Correct. Aldosterone promotes sodium retention and potassium excretion.",
            ),
        ]

    if "micturition reflex" in lower:
        return [
            q(
                "Which autonomic division primarily promotes detrusor contraction during micturition?",
                ["Parasympathetic", "Sympathetic", "Somatic", "Enteric"],
                0,
                "Correct. Parasympathetic outflow drives bladder contraction during voiding.",
            ),
            q(
                "Relaxation of which structure is required for normal voluntary urination?",
                ["External urethral sphincter", "Renal capsule", "Adrenal medulla", "Ureteric papilla"],
                0,
                "Correct. The external urethral sphincter must relax to allow urine passage.",
            ),
        ]

    if "diagnostic tests appropriate to the urinary system" in lower or "urinary tract imaging and diagnostic techniques" in title_lower:
        return [
            q(
                "Which diagnostic imaging modality is commonly used first to assess renal size, architecture, and pelvic dilation?",
                ["Ultrasonography", "Electrocardiography", "Ophthalmoscopy", "Electromyography"],
                0,
                "Correct. Ultrasound is widely used for structural assessment of the urinary tract.",
            ),
            q(
                "Which sample is most useful for assessing urine concentration clinically?",
                ["Urine specific gravity", "Packed cell volume", "Serum bile acids", "Capillary refill time"],
                0,
                "Correct. Urine specific gravity is central to assessing concentration ability.",
            ),
        ]

    if "osteoclasts" in lower or "bone resorption" in lower or ("bone cells" in lower) or "bone mineralisation" in lower or "bone development" in lower:
        return [
            q(
                "Which bone cell is primarily responsible for bone resorption?",
                ["Osteoclast", "Osteoblast", "Osteocyte", "Chondrocyte"],
                0,
                "Correct. Osteoclasts are the primary bone-resorbing cells.",
            ),
            q(
                "What is the main role of osteoblasts in bone biology?",
                ["Production of osteoid and promotion of mineralisation", "Resorption of mineralised bone", "Generation of synovial fluid", "Storage of erythropoietin"],
                0,
                "Correct. Osteoblasts form new bone matrix and promote mineralisation.",
            ),
        ]

    if "synovial joint" in lower or "shoulder joint" in lower or "elbow joint" in lower or "carpal joint" in lower or "joints of the digits" in lower:
        return [
            q(
                "What anatomical feature distinguishes a synovial joint from a fibrous joint?",
                ["A joint cavity lined by synovial membrane", "Direct fusion by fibrous tissue only", "Absence of articular cartilage", "Permanent immobility by design"],
                0,
                "Correct. Synovial joints have a cavity, capsule, and synovial lining.",
            ),
            q(
                "What is a key function of synovial fluid within a synovial joint?",
                ["Lubrication and support of articular cartilage nutrition", "Primary formation of bone", "Anchoring tendon to periosteum", "Replacement of ligamentous stability"],
                0,
                "Correct. Synovial fluid lubricates and supports cartilage health.",
            ),
        ]

    if "anaemia" in lower or "bleeding disorders" in lower or "red blood cell" in lower:
        return [
            q(
                "Which physical finding most strongly supports anaemia on clinical examination?",
                ["Pale mucous membranes", "Head tilt", "Polyphagia with obesity", "Bradycardia from increased oxygen carrying capacity"],
                0,
                "Correct. Pallor is a classic clinical sign of anaemia.",
            ),
            q(
                "Which finding most strongly supports a regenerative anaemia?",
                ["Reticulocytosis", "Severe thrombocytosis alone", "Hyperalbuminaemia", "Marked eosinophilia only"],
                0,
                "Correct. Reticulocytosis supports an appropriate regenerative response.",
            ),
        ]

    if "bronchopneumonia" in lower or "interstitial pneumonia" in lower or "granulomatous pneumonia" in lower or "embolic pneumonia" in lower:
        return [
            q(
                "Which distribution is classically associated with bronchopneumonia?",
                ["Cranioventral lung distribution", "Diffuse dorsal cortical distribution", "Caudal renal medullary distribution", "Periarticular distribution only"],
                0,
                "Correct. Bronchopneumonia classically has a cranioventral distribution.",
            ),
            q(
                "Which type of pneumonia is more often diffuse rather than cranioventral in distribution?",
                ["Interstitial pneumonia", "Aspiration bronchopneumonia only", "Suppurative tracheitis", "Pleural effusion"],
                0,
                "Correct. Interstitial pneumonia is typically more diffuse in distribution.",
            ),
        ]

    if "premedication" in lower or "premedicated patient" in lower or "sedation protocol" in lower and "small animals" in title_lower:
        return [
            q(
                "What is one major purpose of premedication before general anaesthesia?",
                ["Reduce stress and improve peri-anaesthetic handling and analgesia planning", "Induce full surgical anaesthesia on its own in every patient", "Replace monitoring during anaesthesia", "Eliminate the need for informed consent"],
                0,
                "Correct. Premedication aims to improve handling, stress reduction, and anaesthetic planning.",
            ),
            q(
                "Why might route of administration matter for premedication or sedation drugs?",
                ["It affects onset, practicality, and patient stress", "It never changes pharmacodynamics or handling", "Only oral administration is used clinically", "It matters only after recovery"],
                0,
                "Correct. Route choice affects onset and practical management.",
            ),
        ]

    if "concept of notifiable diseases" in lower or "legal basis of notifiable diseases" in lower:
        return [
            q(
                "What makes a disease 'notifiable' in veterinary medicine?",
                ["There is a legal requirement to report suspicion or confirmation to the relevant authority", "It must always be fatal", "It affects only wildlife", "It can be managed without any official involvement"],
                0,
                "Correct. Notifiable diseases carry statutory reporting obligations.",
            ),
            q(
                "Why does the legal basis of notifiable disease matter clinically?",
                ["It determines what action must be taken immediately when disease is suspected", "It only matters after post-mortem examination", "It replaces differential diagnosis", "It applies only to companion animals"],
                0,
                "Correct. Legal status drives immediate reporting and control obligations.",
            ),
        ]

    if "general measures to be undertaken for control of notifiable diseases" in lower:
        return [
            q(
                "What is a key general principle when a notifiable disease is suspected?",
                ["Limit spread while following statutory reporting and movement-control requirements", "Move animals freely until confirmation arrives", "Delay reporting until treatment fails", "Ignore biosecurity if only one animal is affected"],
                0,
                "Correct. Immediate containment and reporting are central principles.",
            ),
            q(
                "Why are movement restrictions used in notifiable disease control?",
                ["To reduce onward transmission while investigation and control proceed", "To improve appetite", "To increase milk yield", "To avoid taking samples"],
                0,
                "Correct. Restricting movement helps contain infectious spread.",
            ),
        ]

    if "anthrax" in lower:
        return [
            q(
                "Why is anthrax treated differently from many routine bacterial diseases in livestock?",
                ["It has major zoonotic and statutory significance", "It is never infectious", "It can only affect companion animals", "There are no public health implications"],
                0,
                "Correct. Anthrax is a high-consequence zoonotic disease with statutory control implications.",
            ),
            q(
                "What is a key self-protection principle when anthrax is suspected?",
                ["Avoid unnecessary carcass opening and follow biosecurity and reporting procedures", "Perform routine necropsy immediately", "Ignore PPE because spores are fragile", "Move the carcass before informing authorities"],
                0,
                "Correct. Anthrax suspicion requires caution because of spore formation and zoonotic risk.",
            ),
        ]

    if "not to get infected yourself" in lower:
        return [
            q(
                "What is the first principle of protecting yourself in a suspected high-risk infectious disease case?",
                ["Use appropriate biosecurity and personal protective equipment", "Handle samples bare-handed for speed", "Ignore zoonotic risk until a lab result returns", "Rely only on vaccination history"],
                0,
                "Correct. Appropriate PPE and biosecurity are core to self-protection.",
            ),
            q(
                "Why should self-protection be considered early rather than after confirmation of disease?",
                ["Exposure may occur before diagnosis is confirmed", "PPE only matters after treatment", "Zoonoses cannot spread before lab confirmation", "Clinical examination eliminates personal risk"],
                0,
                "Correct. Initial handling can already create exposure risk.",
            ),
        ]

    if "national surveillance plan" in lower or "surveillance" in lower and ("animal health" in lower or "government" in lower or "monitoring" in lower):
        return [
            q(
                "What is the main purpose of surveillance in animal health?",
                ["To detect, monitor, and inform control of disease at population level", "To replace clinical examination of individual animals", "To prescribe treatment for every farm automatically", "To eliminate the need for laboratory testing"],
                0,
                "Correct. Surveillance supports detection, monitoring, and control at population level.",
            ),
            q(
                "Why is surveillance important for public and animal health policy?",
                ["It provides evidence for risk assessment and control decisions", "It is only historical record-keeping", "It has no role in outbreak response", "It applies only to notifiable companion animal diseases"],
                0,
                "Correct. Surveillance data guide policy and control strategy.",
            ),
        ]

    if "milk hygiene" in title_lower or ("milk" in lower and "human health" in lower):
        return [
            q(
                "Why is milk hygiene important to human health?",
                ["Milk can transmit pathogens or contaminants if production hygiene is poor", "Milk hygiene only affects taste", "Pasteurisation makes all hygiene irrelevant", "Milk hygiene matters only in sheep"],
                0,
                "Correct. Poor milk hygiene can create food safety risk.",
            ),
            q(
                "Which factor threatens the shelf life and safety of milk most directly?",
                ["Microbial contamination", "Hoof overgrowth", "Cardiac arrhythmia", "Patellar luxation"],
                0,
                "Correct. Microbial contamination is a key threat to milk safety and longevity.",
            ),
        ]

    if "residue testing" in title_lower or "withdrawal periods" in lower or "residue sampling" in lower or "suspicion of residues" in lower:
        return [
            q(
                "What is the purpose of a withdrawal period in food-producing animals?",
                ["To reduce the risk of violative residues entering the food chain", "To improve sedation quality", "To prevent all infectious disease", "To replace record keeping"],
                0,
                "Correct. Withdrawal periods protect food safety by allowing residues to deplete.",
            ),
            q(
                "Why is residue sampling performed in abattoirs?",
                ["To detect potential breaches of food safety relating to veterinary medicines or contaminants", "To classify orthopaedic disease", "To determine carcass breed only", "To assess lameness score after slaughter"],
                0,
                "Correct. Residue sampling is part of food safety monitoring.",
            ),
        ]

    if "chronic kidney disease" in title_lower or "proteinuric kidney disease" in lower or "iris" in lower or "acvim" in lower:
        if "umbrella term" in lower:
            return [
                q(
                    "Why is chronic kidney disease described as an umbrella term?",
                    ["It includes multiple different pathological processes that result in persistent renal dysfunction", "It refers to one single histological lesion only", "It is only another term for acute kidney injury", "It applies only to protein-losing nephropathy"],
                    0,
                    "Correct. CKD is a broad clinical syndrome with multiple possible underlying pathologies.",
                ),
                q(
                    "What feature distinguishes chronic kidney disease from isolated transient azotaemia?",
                    ["Persistent renal abnormality over time", "One single high creatinine after dehydration", "Only the presence of vomiting", "Any urinary tract infection"],
                    0,
                    "Correct. Chronicity and persistence are central to CKD diagnosis.",
                ),
            ]
        if "causes of ckd" in lower or "differ in dogs and cats" in lower:
            return [
                q(
                    "Why do common causes of chronic kidney disease differ between dogs and cats?",
                    ["Species differ in the prevalence of underlying renal pathologies", "CKD always has the same cause in every species", "Cats cannot develop CKD", "Dogs only develop renal disease after toxin exposure"],
                    0,
                    "Correct. Species differences in common renal disorders influence the usual causes of CKD.",
                ),
                q(
                    "Which test group is central when clinically suspecting CKD in dogs or cats?",
                    ["Clinical pathology including renal biochemistry and urinalysis", "ECG and echocardiography only", "Faecal egg counts", "Dental charting"],
                    0,
                    "Correct. Clinical pathology is central to diagnosis and assessment of CKD.",
                ),
            ]
        if "diagnosis of ckd" in lower:
            return [
                q(
                    "What is needed to diagnose chronic kidney disease rather than a transient renal abnormality?",
                    ["Evidence of persistent renal dysfunction or structural renal abnormality over time", "A single episode of dehydration", "One isolated low urine volume", "Any urinary tract infection"],
                    0,
                    "Correct. CKD diagnosis depends on persistence and evidence of chronic renal abnormality.",
                ),
                q(
                    "Which combination best supports a diagnosis of CKD?",
                    ["Persistent azotaemia or renal abnormalities together with inappropriate urine concentration or structural evidence", "Only one stress hyperglycaemia result", "One normal ultrasound scan", "Only a heart murmur"],
                    0,
                    "Correct. CKD diagnosis uses persistent clinicopathological or structural evidence of renal disease.",
                ),
            ]
        if "iris" in lower or "staging and management of ckd" in lower:
            return [
                q(
                    "What is the main purpose of IRIS staging in chronic kidney disease?",
                    ["To classify severity and help guide monitoring and management", "To identify the exact histological lesion in every kidney", "To replace blood pressure measurement", "To determine anaesthetic protocol only"],
                    0,
                    "Correct. IRIS staging helps standardise assessment and management of CKD.",
                ),
                q(
                    "Which additional factors may be used alongside stage in IRIS management planning?",
                    ["Proteinuria and blood pressure", "Coat colour and breed size only", "Dental chart score", "Joint range of motion"],
                    0,
                    "Correct. IRIS sub-staging commonly includes proteinuria and blood pressure.",
                ),
            ]
        if "acvim" in lower or "proteinuric kidney disease" in lower:
            return [
                q(
                    "Why is proteinuria important in chronic kidney disease management?",
                    ["It can indicate ongoing glomerular disease and influence prognosis and treatment", "It is irrelevant if creatinine is normal", "It only occurs after urinary obstruction", "It replaces blood pressure monitoring"],
                    0,
                    "Correct. Proteinuria is clinically important in staging and management of renal disease.",
                ),
                q(
                    "What is the purpose of ACVIM guidance in proteinuric kidney disease?",
                    ["To support consistent investigation and treatment decisions", "To define anaesthetic depth", "To classify heart murmurs", "To replace urinalysis"],
                    0,
                    "Correct. ACVIM guidance helps standardise clinical management of proteinuric kidney disease.",
                ),
            ]
        return [
            q(
                "What is the main purpose of IRIS staging in chronic kidney disease?",
                ["To classify severity and help guide monitoring and management", "To identify the exact histological lesion in every kidney", "To replace blood pressure measurement", "To determine anaesthetic protocol only"],
                0,
                "Correct. IRIS staging helps standardise assessment and management of CKD.",
            ),
            q(
                "Which variable is central to initial IRIS staging of CKD?",
                ["Serum creatinine or equivalent renal function marker", "Packed cell volume alone", "Cardiac murmur grade", "Faecal consistency score"],
                0,
                "Correct. Renal function markers such as creatinine are central to IRIS staging.",
            ),
        ]

    if "male neutering" in title_lower or "orchiectomy" in lower or "cryptorchid" in lower or "vasectomy" in lower or "scrotal ablation" in lower:
        if "routine surgical castration" in lower or "open vs closed" in lower or "orchiectomy" in lower:
            return [
                q(
                    "What is the key surgical distinction between open and closed castration techniques?",
                    ["Whether the vaginal tunic is incised or left intact", "Whether skin is clipped", "Whether absorbable suture is used", "Whether the patient is male or female"],
                    0,
                    "Correct. Open and closed techniques differ mainly in management of the vaginal tunic.",
                ),
                q(
                    "Why might a surgeon choose a closed castration technique in some patients?",
                    ["It may reduce exposure of deeper structures and is used in some contexts to control contamination risk", "It avoids all need for ligatures", "It is only used in rabbits", "It prevents all postoperative swelling"],
                    0,
                    "Correct. Technique choice depends on case factors and surgical preference.",
                ),
            ]
        if "cryptorchid" in lower:
            return [
                q(
                    "Why does cryptorchid castration require a different approach from routine orchiectomy?",
                    ["The retained testis may be intra-abdominal or inguinal and must first be located", "The retained testis has no blood supply", "Cryptorchid testes cannot be removed surgically", "It is performed only under local anaesthesia"],
                    0,
                    "Correct. The retained testis must be located and approached appropriately.",
                ),
                q(
                    "What is a major advantage of laparoscopic cryptorchidectomy in suitable cases?",
                    ["Minimally invasive access to retained abdominal testes", "It eliminates the need to locate the testis", "It is only for dogs with scrotal testes", "It replaces postoperative analgesia"],
                    0,
                    "Correct. Laparoscopy can provide minimally invasive access in suitable cryptorchid cases.",
                ),
            ]
        if "scrotal ablation" in lower or "vasectomy" in lower:
            return [
                q(
                    "Why is vasectomy different from castration in outcome?",
                    ["It interrupts sperm transport without removing the testes", "It removes all androgen production", "It is used only for retained testes", "It prevents all scrotal pathology"],
                    0,
                    "Correct. Vasectomy affects fertility but leaves the testes in place.",
                ),
                q(
                    "What is a key perioperative consideration when planning neutering surgery?",
                    ["Appropriate analgesia and postoperative care", "Avoiding any owner discussion", "Withholding aseptic preparation", "Skipping recovery monitoring"],
                    0,
                    "Correct. Analgesia and postoperative care planning are central to good neutering practice.",
                ),
            ]
        if "rabbits, cats, and dogs" in lower:
            return [
                q(
                    "Why may neutering choices differ between rabbits, cats, and dogs?",
                    ["Species differ in anatomy, common techniques, and perioperative considerations", "The same surgical approach is always used in all three species", "Only body size changes, not technique", "Species differences matter only after surgery"],
                    0,
                    "Correct. Species differences influence technique and perioperative planning.",
                ),
                q(
                    "Which feature is especially relevant when comparing neutering options across species?",
                    ["Species-specific anatomy and analgesic planning", "Only coat colour", "Only owner preference", "Only the clinic schedule"],
                    0,
                    "Correct. Technique and perioperative planning must reflect species-specific differences.",
                ),
            ]
        return [
            q(
                "Which factor most strongly changes the surgical approach in male neutering between a routine castration and a cryptorchid castration?",
                ["Whether the testis is normally descended or retained", "The colour of the scrotal skin", "Whether the patient has a microchip", "The day of the week"],
                0,
                "Correct. A retained testis changes the surgical approach substantially.",
            ),
            q(
                "Why might open and closed castration techniques be discussed separately?",
                ["They differ in how the vaginal tunic is managed and in some practical risks or indications", "They are identical procedures with different names only", "One is used only in females", "They differ only in skin closure colour"],
                0,
                "Correct. Open and closed techniques differ in handling of the vaginal tunic and some indications.",
            ),
        ]

    if "farm animal welfare assessment" in title_lower or "welfare assessment" in lower and "farm" in title_lower:
        if "welfare law" in lower:
            return [
                q(
                    "Why is farm animal welfare law important to the veterinary profession?",
                    ["It defines legal responsibilities and thresholds relevant to welfare decisions and actions", "It is only relevant to farmers and not veterinarians", "It replaces clinical judgement", "It applies only at slaughter"],
                    0,
                    "Correct. Welfare law shapes professional duties and intervention thresholds.",
                ),
                q(
                    "What is a likely role of the vet when welfare law is relevant on farm?",
                    ["Interpret welfare concerns and act within professional and legal responsibilities", "Ignore welfare unless criminal proceedings begin", "Enforce all law independently without communication", "Focus only on production and not welfare"],
                    0,
                    "Correct. Veterinarians must integrate welfare assessment with legal and professional duties.",
                ),
            ]
        if "assessments may be designed and used" in lower or "incorporated into legislation and assurance schemes" in lower:
            return [
                q(
                    "Which is an example of an animal-based measure that may contribute to a welfare assessment?",
                    ["Lameness score", "Colour of the feed trough", "Farm postcode", "Breed name alone"],
                    0,
                    "Correct. Animal-based measures such as lameness scores are important welfare indicators.",
                ),
                q(
                    "Why are welfare assessments used in assurance schemes or legislation?",
                    ["They provide structured evidence about welfare standards and outcomes", "They replace all husbandry decisions", "They are only for academic projects", "They can be based on paperwork alone with no animal assessment"],
                    0,
                    "Correct. Welfare assessments provide structured evidence relevant to standards and compliance.",
                ),
            ]
        if "stakeholders" in lower or "ethical situations" in lower:
            return [
                q(
                    "Which person or group is commonly a stakeholder in a farm animal welfare decision?",
                    ["Farmer or owner", "Only the radiographer", "Only the anaesthetist", "No one beyond the animal"],
                    0,
                    "Correct. Farmers, owners, vets, and others may all be stakeholders.",
                ),
                q(
                    "Why should stakeholder identification matter in welfare case discussion?",
                    ["Different stakeholders may have responsibilities, constraints, and ethical perspectives affecting the decision", "Stakeholders are irrelevant once disease is diagnosed", "Only the animal's breed matters", "It is only important in companion animal practice"],
                    0,
                    "Correct. Welfare decisions often involve multiple responsibilities and perspectives.",
                ),
            ]
        return [
            q(
                "Which type of measure is commonly used in farm animal welfare assessment?",
                ["Animal-based indicator such as lameness or body condition", "Only the paint colour of the building", "Only the farm postcode", "Only the breed name"],
                0,
                "Correct. Welfare assessments often include animal-based indicators such as lameness or body condition.",
            ),
            q(
                "Why do welfare assessment decisions often involve multiple stakeholders?",
                ["Because animal welfare, legal duties, economics, and husbandry responsibilities may all intersect", "Because welfare decisions are only the vet's concern", "Because legislation excludes owners and farmers", "Because stakeholders are irrelevant once scoring is done"],
                0,
                "Correct. Welfare decision-making often involves several parties and competing considerations.",
            ),
        ]

    if "radiotherapy" in lower or "surgical oncology" in lower or "mast cell tumour" in lower or ("oncology 2" in title_lower):
        if "treatment modalities" in lower:
            return [
                q(
                    "Which is a recognised treatment modality in veterinary oncology?",
                    ["Surgery", "Only physiotherapy", "Only behavioural modification", "Only passive monitoring"],
                    0,
                    "Correct. Surgery is one of the main treatment modalities in oncology, alongside others such as chemotherapy and radiotherapy.",
                ),
                q(
                    "Why are multiple treatment modalities considered in oncology?",
                    ["Different tumours vary in behaviour, location, and response to treatment", "Every tumour should be treated by surgery alone", "Radiotherapy is never used in oncology", "Chemotherapy is only for benign disease"],
                    0,
                    "Correct. Multimodal planning depends on tumour type and case context.",
                ),
            ]
        if "radiotherapy" in lower:
            return [
                q(
                    "What is a major principle of radiotherapy in oncology?",
                    ["Deliver a therapeutic radiation dose to tumour tissue while limiting damage to surrounding normal tissue", "Irradiate every tumour regardless of tissue tolerance", "Use radiotherapy only for infectious disease", "Replace all histopathology before treatment"],
                    0,
                    "Correct. Radiotherapy aims to treat tumour tissue while protecting normal tissues as far as possible.",
                ),
                q(
                    "Why is radiotherapy availability variable between practices?",
                    ["It requires specialist equipment, planning, and infrastructure", "It can be performed with standard dental equipment", "It is no longer used in oncology", "It is available in every consultation room"],
                    0,
                    "Correct. Radiotherapy requires specialist facilities and expertise.",
                ),
            ]
        if "surgical planning for tumours" in lower or "different methods of surgical resection" in lower or "excision or debulking" in lower:
            return [
                q(
                    "Why does tumour surgery require planning of margins before incision?",
                    ["The expected biological behaviour of the tumour influences how much tissue should be removed", "Margins are only decided after wound closure", "All tumours require the same margin", "Margins do not affect recurrence risk"],
                    0,
                    "Correct. Margin planning depends on likely tumour behaviour and surgical goals.",
                ),
                q(
                    "What is the difference between excisional surgery and debulking in oncology?",
                    ["Excisional surgery aims to remove the lesion completely, whereas debulking reduces tumour volume without full removal", "Debulking always removes a wider margin", "They are identical procedures", "Debulking is only used for benign lesions"],
                    0,
                    "Correct. Excision and debulking have different surgical goals.",
                ),
            ]
        if "mast cell tumour" in lower:
            return [
                q(
                    "Why is surgical margin planning especially important for mast cell tumours?",
                    ["Local biological behaviour influences recurrence risk after excision", "Mast cell tumours never recur after any surgery", "Margins are irrelevant if the tumour is cutaneous", "Only chemotherapy is used for mast cell tumours"],
                    0,
                    "Correct. Surgical planning and margins are important in mast cell tumour management.",
                ),
                q(
                    "Which factor may influence therapeutic planning for a dog or cat with a mast cell tumour?",
                    ["Tumour location and expected biological behaviour", "Only the patient's coat colour", "Only the owner's postcode", "Only the day the tumour was first noticed"],
                    0,
                    "Correct. Site and behaviour influence whether surgery alone is adequate and what adjunctive therapy may be needed.",
                ),
            ]
        return [
            q(
                "What is a major principle of radiotherapy in oncology?",
                ["Deliver a therapeutic radiation dose to tumour tissue while limiting damage to surrounding normal tissue", "Irradiate every tumour regardless of tissue tolerance", "Use radiotherapy only for infectious disease", "Replace all histopathology before treatment"],
                0,
                "Correct. Radiotherapy aims to treat tumour tissue while protecting normal tissues as far as possible.",
            ),
            q(
                "Why is treatment planning important before surgical excision of a tumour?",
                ["Required margins and reconstructive options depend on tumour behaviour and location", "All tumours should be debulked in the same way", "Margins do not influence recurrence risk", "Surgical planning can ignore diagnosis"],
                0,
                "Correct. Tumour type and location strongly influence surgical planning and margins.",
            ),
        ]

    if "equine breeding - part b" in title_lower:
        return [
            q(
                "Which technique is commonly used to assess a mare's reproductive tract during breeding management?",
                ["Ultrasonography", "Electrocardiography", "Orthopaedic radiography", "Faecal flotation"],
                0,
                "Correct. Ultrasound is central to reproductive management in mares.",
            ),
            q(
                "Why is timing around ovulation important in equine breeding management?",
                ["Breeding success depends on coordinating mating or insemination with the mare's cycle", "Timing has no effect on fertility", "Only stallion age matters", "It only matters after foaling"],
                0,
                "Correct. Timing around ovulation is central to breeding efficiency.",
            ),
        ]

    if "how do we treat pain in animals" in title_lower or "how do we assess pain in animals" in title_lower:
        return [
            q(
                "Which drug class is commonly used for perioperative analgesia in veterinary patients?",
                ["Opioids", "Beta-lactams", "Anthelmintics", "Antifungals"],
                0,
                "Correct. Opioids are widely used as part of perioperative analgesia.",
            ),
            q(
                "Why is multimodal analgesia often preferred?",
                ["It targets pain through more than one mechanism", "It uses only one drug at the highest possible dose", "It removes the need to assess pain", "It is only relevant in horses"],
                0,
                "Correct. Multimodal analgesia combines mechanisms to improve pain control.",
            ),
        ]

    if "notifiable diseases in horses" in title_lower or "notifiable diseases: foot and mouth" in title_lower or "notifiable diseases : bovine tb" in title_lower or "notifiable diseases: swine fever" in title_lower or "notifiable diseases: advanced concepts" in title_lower:
        return [
            q(
                "What is the correct immediate action if a notifiable disease is suspected?",
                ["Follow statutory reporting requirements without delay", "Wait for routine follow-up next week", "Treat empirically and do not report", "Move animals to another premises first"],
                0,
                "Correct. Suspected notifiable disease requires immediate statutory action.",
            ),
            q(
                "Why are some diseases designated as notifiable?",
                ["Their control has major animal health, public health, or trade importance", "They always affect only one individual animal", "They are only relevant in referral hospitals", "They never require official involvement"],
                0,
                "Correct. Notifiable status reflects wider consequences and control priorities.",
            ),
        ]

    if "travelling dogs and global diseases" in title_lower:
        return [
            q(
                "Why are travelling dogs relevant to global disease risk?",
                ["They may import pathogens or vectors not usually encountered locally", "Travel has no effect on infectious disease exposure", "Only diet changes during travel matter", "Travel affects only orthopaedic disease"],
                0,
                "Correct. Travel can expose dogs to and transport pathogens or vectors.",
            ),
            q(
                "Which type of information is most important when assessing disease risk in a travelled dog?",
                ["Travel history including destination and preventive measures", "Coat colour only", "Favourite food only", "Whether the dog is left-pawed"],
                0,
                "Correct. Travel history is central to assessing imported disease risk.",
            ),
        ]

    if "ovine abortion" in title_lower or "vph and pathology" in title_lower:
        return [
            q(
                "Which sample is especially valuable in an abortion investigation in farm animals?",
                ["Placenta", "Corneal swab only", "Joint fluid only", "Cerumen sample"],
                0,
                "Correct. Placental examination and sampling are often highly informative in abortion work-ups.",
            ),
            q(
                "Why is abortion investigation important beyond the individual dam?",
                ["It may have flock-level, zoonotic, and public health implications", "It only affects one pregnancy and nothing else", "It is never relevant to biosecurity", "It matters only if the fetus survives"],
                0,
                "Correct. Abortion cases can have wider flock and public health importance.",
            ),
        ]

    if "understanding renal pathology" in title_lower or "acute kidney injury" in title_lower:
        return [
            q(
                "Which lesion pattern is consistent with renal pathology affecting tubular function?",
                ["Tubular necrosis", "Endocardial fibrosis", "Bronchial collapse", "Meniscal rupture"],
                0,
                "Correct. Tubular necrosis is a key renal pathological process.",
            ),
            q(
                "Why is it important to distinguish acute kidney injury from chronic kidney disease?",
                ["Prognosis, pathology, and management priorities differ", "They are managed identically", "Only CKD affects urine production", "AKI never requires urgent intervention"],
                0,
                "Correct. AKI and CKD differ in pathology, urgency, and prognosis.",
            ),
        ]

    if "monitor general anaesthesia" in title_lower or "how do you monitor general anaesthesia" in title_lower:
        return [
            q(
                "Which parameter is especially useful for monitoring ventilation during anaesthesia?",
                ["Capnography", "Urine dipstick", "Body condition score", "Schirmer tear test"],
                0,
                "Correct. Capnography is a key monitoring tool for ventilation.",
            ),
            q(
                "Why is keeping an anaesthetic record important?",
                ["It supports monitoring trends, decision-making, and clinical accountability", "It replaces patient observation", "It is only for legal disputes", "It has no role once recovery starts"],
                0,
                "Correct. An anaesthetic record is clinically and professionally important.",
            ),
        ]

    if "basic suturing skills" in title_lower or "first principles of skin surgery" in title_lower:
        return [
            q(
                "Which knot is commonly taught as a basic secure hand or instrument-tied knot in surgery?",
                ["Square knot", "Slip knot only", "Running bowline", "Fisherman's knot"],
                0,
                "Correct. The square knot is a standard foundational surgical knot.",
            ),
            q(
                "Why is needle handling technique important in basic suturing?",
                ["It improves accuracy and reduces tissue trauma and injury risk", "It only changes cosmetic appearance", "It removes the need for asepsis", "It matters only with skin staples"],
                0,
                "Correct. Good needle handling improves safety and tissue handling.",
            ),
        ]

    if "further clinical skills 2" in title_lower:
        return [
            q(
                "What is a key principle when collecting a milk sample for bacteriology?",
                ["Use aseptic technique to minimise contamination", "Sample after touching the teat end with ungloved hands", "Mix milk from multiple cows in one pot", "Avoid teat preparation to save time"],
                0,
                "Correct. Sterile sampling technique is important to reduce contamination.",
            ),
            q(
                "Why is vacutainer technique useful during blood sampling?",
                ["It can improve sample collection efficiency and reduce handling errors", "It replaces venepuncture skill", "It is only used in birds", "It guarantees haemolysis"],
                0,
                "Correct. Good vacutainer technique supports efficient sample collection.",
            ),
        ]

    if "anaesthesia and the environment" in title_lower:
        return [
            q(
                "Why are inhalational anaesthetics discussed in environmental sustainability?",
                ["Some have substantial global warming potential", "They are environmentally neutral by definition", "Only injectable drugs affect emissions", "They are destroyed fully before scavenging"],
                0,
                "Correct. Some inhalants have substantial greenhouse impact.",
            ),
            q(
                "What is a common principle of lower-flow anaesthesia?",
                ["Reduce fresh gas flow while maintaining safe anaesthetic delivery and monitoring", "Eliminate oxygen use", "Switch off scavenging", "Avoid monitoring inspired gases"],
                0,
                "Correct. Lower-flow techniques aim to reduce waste while remaining safe.",
            ),
        ]

    if "allometric growth" in lower or "body composition important when discussing growth in farm animals" in lower:
        return [
            q(
                "What does allometric growth describe?",
                ["Different body parts growing at different relative rates", "Equal proportional growth of all tissues", "Only bone growth after puberty", "Growth that occurs only in males"],
                0,
                "Correct. Allometric growth means different structures grow at different rates.",
            ),
                q(
                    "Why is body composition important when discussing growth in farm animals?",
                    ["Growth can change proportions of muscle, fat, and bone with production consequences", "Only liveweight matters", "Body composition is unaffected by nutrition", "It matters only at slaughter inspection"],
                    0,
                    "Correct. Composition changes are important for production and biology of growth.",
                ),
            ]

    if "the lucky cat" in title_lower or "the dyspnoeic cat" in title_lower:
        return [
            q(
                "Why is a structured problem list important in a complex small animal case?",
                ["It helps prioritise urgent problems and guide differentials and tests", "It only matters after discharge", "It replaces history taking", "It is only useful for teaching rounds"],
                0,
                "Correct. A structured problem list supports safe and focused case reasoning.",
            ),
            q(
                "What should influence the order of clinical investigation in a complex case?",
                ["Urgency and likely clinical significance of the identified problems", "Only the easiest test available", "Only the owner's favourite option", "Only the order of lecture topics"],
                0,
                "Correct. Investigation order should reflect urgency and diagnostic value.",
            ),
        ]

    if "why is abattoir process design important in public health?" in lower or "what is a key veterinary role in food animal public health at the abattoir?" in lower:
        return [
            q(
                "Why is abattoir process design important in public health?",
                ["It helps reduce contamination and support hygienic food production", "It only affects carcass appearance", "It sits outside food safety", "It matters only for equine surgery"],
                0,
                "Correct. Process and layout influence contamination control and food safety.",
            ),
            q(
                "What is a key veterinary role in food animal public health at the abattoir?",
                ["Supporting inspection and food safety compliance", "Performing orthopaedic surgery on carcasses", "Managing anaesthetic recovery", "Determining milk yield"],
                0,
                "Correct. Veterinary roles include inspection, welfare oversight, and food safety responsibilities.",
            ),
        ]

    if "oncology 3" in title_lower:
        return [
            q(
                "What is a major reason medical oncology may be used in cancer treatment?",
                ["To treat systemic or residual disease not addressed by surgery alone", "To replace diagnosis", "To treat only non-neoplastic inflammation", "To avoid discussing prognosis"],
                0,
                "Correct. Medical oncology is often important for systemic or residual disease control.",
            ),
            q(
                "Why should adverse effects be considered when planning chemotherapy?",
                ["Treatment choice must balance likely benefit against risks and quality of life", "Adverse effects are irrelevant in oncology", "Only tumour size matters", "Chemotherapy is always curative"],
                0,
                "Correct. Oncology planning must weigh benefits, adverse effects, and goals of care.",
            ),
        ]

    if "feline infectious diseases" in title_lower:
        return [
            q(
                "Which infectious agent is a common cause of feline upper respiratory disease?",
                ["Feline herpesvirus", "Mannheimia haemolytica", "Brucella abortus", "Taenia saginata"],
                0,
                "Correct. Feline herpesvirus is a common cause of feline upper respiratory disease.",
            ),
            q(
                "Why is source quality important when reviewing feline infectious disease information?",
                ["Diagnosis and management depend on agent-specific evidence", "Any general pet forum is sufficient", "All feline infections are managed the same way", "Sources are only needed after treatment fails"],
                0,
                "Correct. Accurate agent-specific sources are important for good case management.",
            ),
        ]

    if "lifecycles and epidemiology of key veterinary parasites" in title_lower or "travelling dogs and global diseases" in title_lower or "lifecycles" in lower and "parasite" in lower:
        return [
            q(
                "Why is understanding parasite lifecycle important in control planning?",
                ["Control measures work best when matched to transmission stages and hosts", "Lifecycles are only academic and do not affect control", "Only adult parasites matter", "Lifecycle knowledge replaces diagnosis"],
                0,
                "Correct. Effective control depends on interrupting relevant stages in transmission.",
            ),
            q(
                "Which epidemiological factor most influences parasite exposure risk?",
                ["Host, environment, and management interactions", "Coat colour only", "Whether the animal is left-pawed", "Only the clinic postcode"],
                0,
                "Correct. Exposure risk depends on the interaction of host, environment, and management factors.",
            ),
        ]

    if "wonky cat" in title_lower or "vestibular" in title_lower:
        return [
            q(
                "Which sign is typical of vestibular ataxia?",
                ["Lean or fall to one side with head tilt", "Symmetrical exercise intolerance only", "Isolated blindness without balance change", "Severe pruritus"],
                0,
                "Correct. Vestibular ataxia commonly causes leaning, falling, and head tilt.",
            ),
            q(
                "Which feature may help distinguish central from peripheral vestibular disease?",
                ["Presence of other cranial nerve deficits or altered mentation", "Colour of the paw pads", "Body condition score alone", "Coat length"],
                0,
                "Correct. Central vestibular disease often has additional neurological deficits or mentation changes.",
            ),
        ]

    if "fitting dog" in title_lower:
        return [
            q(
                "Which sign is most consistent with a forebrain seizure disorder?",
                ["Episodic seizure activity with post-ictal behavioural change", "Isolated radial nerve paralysis", "Bilateral hip luxation", "Nasal discharge only"],
                0,
                "Correct. Seizures with post-ictal change strongly support forebrain disease.",
            ),
            q(
                "Why might CSF sampling be useful in a seizure work-up after structural disease is suspected?",
                ["It may support investigation of inflammatory or infectious intracranial disease", "It directly treats epilepsy", "It replaces MRI in every case", "It is used only to confirm behavioural disease"],
                0,
                "Correct. CSF can support investigation of inflammatory or infectious CNS disease.",
            ),
        ]

    if "dizzy sheep" in title_lower:
        return [
            q(
                "Which lesion location would best explain vestibular signs in a sheep with a neurological disease process?",
                ["Brainstem or vestibular apparatus", "Distal phalanx only", "Abomasal mucosa only", "Testis only"],
                0,
                "Correct. Vestibular signs localise to the vestibular system or its central connections.",
            ),
            q(
                "Why are some parasitic and prion diseases in sheep important beyond the individual case?",
                ["They may have flock-level, public health, or statutory significance", "They only affect cosmetic appearance", "They never affect control policy", "They are irrelevant once one animal dies"],
                0,
                "Correct. Some sheep neurological diseases have wider control and public health implications.",
            ),
        ]

    if "developmental orthopaedic disease" in lower or "elbow dysplasia" in lower or "fragmented medial coronoid" in lower or "osteochondritis dissecans" in lower:
        return [
            q(
                "Which developmental orthopaedic problem is classically associated with the canine elbow?",
                ["Fragmented medial coronoid process", "Mitral valve dysplasia", "Pyometra", "Guttural pouch empyema"],
                0,
                "Correct. Fragmented medial coronoid process is a classic elbow developmental disease.",
            ),
            q(
                "Why are breed, growth rate, diet, and exercise relevant in developmental elbow disease?",
                ["They can influence risk and pathophysiology of developmental orthopaedic disease", "They stop mattering once lameness is seen", "Only trauma matters", "Only radiographic positioning matters"],
                0,
                "Correct. Developmental orthopaedic disease reflects multiple interacting risk factors.",
            ),
        ]

    if "forelimb 1" in title_lower or "forelimb 2" in title_lower or "hindlimb 2 practical" in title_lower or "hindlimb 1 practical" in title_lower:
        return [
            q(
                "Which movement occurs when the angle between adjacent limb segments decreases?",
                ["Flexion", "Extension", "Abduction", "Supination only"],
                0,
                "Correct. Flexion decreases the angle at a joint.",
            ),
            q(
                "What is the main functional difference between extrinsic and intrinsic limb muscles?",
                ["Extrinsic muscles attach the limb to the trunk, whereas intrinsic muscles move joints within the limb", "Extrinsic muscles are only in the hindlimb", "Intrinsic muscles never have nerve supply", "There is no practical distinction"],
                0,
                "Correct. Extrinsic muscles connect limb to trunk; intrinsic muscles act within the limb itself.",
            ),
        ]

    if "local and regional anaesthesia" in title_lower or "cornual nerve block" in lower or "epidural anaesthesia" in lower:
        return [
            q(
                "What is a major advantage of local or regional anaesthetic techniques?",
                ["They can improve analgesia while reducing reliance on systemic anaesthetic depth", "They guarantee unconsciousness on their own in every patient", "They replace aseptic technique", "They make toxicity impossible"],
                0,
                "Correct. Local and regional techniques support multimodal analgesia and may reduce systemic requirements.",
            ),
            q(
                "Why does local anaesthetic toxicity need to be recognised promptly?",
                ["Systemic toxicity can produce serious neurological and cardiovascular effects", "Toxicity is always limited to temporary coat colour change", "There is no systemic effect if the drug is injected IV", "Only ruminants can show toxicity"],
                0,
                "Correct. Systemic local anaesthetic toxicity can be severe and requires prompt action.",
            ),
        ]

    if "normal brain anatomy" in lower:
        return [
            q(
                "A lesion affecting the cerebellum would most directly be expected to alter which function?",
                ["Coordination of movement", "Urine concentration", "Cardiac valve closure", "Bile production"],
                0,
                "Correct. Cerebellar lesions classically affect coordination.",
            ),
            q(
                "Which region is most associated with conscious behaviour and seizure generation?",
                ["Cerebrum", "Medulla only", "Pituitary stalk", "Meninges"],
                0,
                "Correct. The cerebrum is central to conscious perception, behaviour, and many seizure presentations.",
            ),
        ]

    if "neuroglia" in lower:
        return [
            q(
                "Which CNS glial cell is responsible for myelinating axons?",
                ["Oligodendrocyte", "Schwann cell", "Satellite cell", "Fibroblast"],
                0,
                "Correct. Oligodendrocytes myelinate CNS axons.",
            ),
            q(
                "Which neuroglial cell acts as the resident macrophage-like cell of the CNS?",
                ["Microglia", "Astrocyte", "Ependymal cell", "Oligodendrocyte"],
                0,
                "Correct. Microglia are the immune surveillance cells of the CNS.",
            ),
        ]

    if "dermatomes" in lower and "plexi" in lower and "ganglia" in lower:
        return [
            q(
                "What is a dermatome?",
                ["An area of skin supplied by sensory fibres from one spinal nerve", "A bundle of only motor neurons within the cerebrum", "A synovial pouch around a tendon", "A cluster of glial cells in white matter"],
                0,
                "Correct. A dermatome is a cutaneous sensory territory of a spinal nerve.",
            ),
            q(
                "Which statement correctly distinguishes a plexus from a ganglion?",
                ["A plexus is a network of intersecting nerves, while a ganglion is a collection of neuronal cell bodies outside the CNS", "A plexus is a CNS nucleus and a ganglion is a meningeal layer", "Both terms describe layers of the spinal cord meninges", "Both terms refer to types of reflex only"],
                0,
                "Correct. Plexi are nerve networks; ganglia are peripheral neuronal cell body collections.",
            ),
        ]

    if "vestibular" in lower or "nystagmus" in lower or ("ataxia" in lower and "vestibular" in lower):
        return [
            q(
                "Which clinical sign is most characteristic of vestibular dysfunction?",
                ["Head tilt", "Intention tremor without balance loss", "Generalised muscle hypertrophy", "Polyuria"],
                0,
                "Correct. Head tilt is a classic sign of vestibular dysfunction.",
            ),
            q(
                "Why does vestibular disease often cause nystagmus?",
                ["Abnormal vestibular input disturbs the vestibulo-ocular reflex", "Because the optic nerve is always inflamed", "It is caused by renal failure", "Because all ataxia produces retinal detachment"],
                0,
                "Correct. Vestibular dysfunction disrupts normal eye movement control.",
            ),
        ]

    if "prions" in lower or "scrapie" in lower or "bse" in lower:
        return [
            q(
                "What is the infectious agent in prion disease?",
                ["An abnormally folded protein", "A DNA virus", "A Gram-negative bacterium", "A fungal spore"],
                0,
                "Correct. Prion diseases are caused by misfolded proteins.",
            ),
            q(
                "Why is scrapie of regulatory importance?",
                ["It is a transmissible spongiform encephalopathy with surveillance and control implications", "It is only a cosmetic skin disease", "It affects only poultry", "It has no implications beyond the individual animal"],
                0,
                "Correct. Scrapie is a TSE with important surveillance and control significance.",
            ),
        ]

    if "coenurosis" in lower or "taenia" in lower or "echinococcus" in lower:
        return [
            q(
                "Why are some Taenia and Echinococcus species important in veterinary public health?",
                ["They may involve zoonotic risk or important disease in intermediate hosts", "They only affect hoof horn growth", "They are irrelevant outside dogs", "They cannot involve livestock"],
                0,
                "Correct. Some cestodes are important because of zoonotic or production-animal disease implications.",
            ),
            q(
                "In a cestode lifecycle, what is the definitive host?",
                ["The host in which the adult parasite matures and reproduces", "The host with the most severe clinical signs", "The host that is always a herbivore", "The host that carries only larval stages"],
                0,
                "Correct. The definitive host carries the adult reproductive stage.",
            ),
        ]

    if "brachial nerve plexus" in lower or "brachial plexus" in lower or "forelimb" in title_lower and ("innervation" in lower or "nerves" in lower):
        return [
            q(
                "The brachial plexus primarily supplies nerves to which region?",
                ["Thoracic limb", "Pelvic limb", "Tail only", "Abdominal viscera only"],
                0,
                "Correct. The brachial plexus supplies the thoracic limb.",
            ),
            q(
                "Which major nerve arises from the brachial plexus and innervates extensors of the elbow, carpus, and digits?",
                ["Radial nerve", "Femoral nerve", "Sciatic nerve", "Obturator nerve"],
                0,
                "Correct. The radial nerve is the main extensor nerve of the thoracic limb.",
            ),
        ]

    if "forebrain" in lower or "seizure" in lower or "cerebral cortex" in lower or "mental status" in lower:
        return [
            q(
                "Which feature most strongly supports a forebrain lesion in a neurological case?",
                ["Seizures or altered behaviour", "Isolated lower motor neuron paresis to one limb only", "Absent panniculus with normal mentation only", "Loss of patellar reflex only"],
                0,
                "Correct. Seizures and behavioural change are classic forebrain signs.",
            ),
            q(
                "Why are seizures usually localised to the forebrain rather than the spinal cord?",
                ["Seizures arise from abnormal activity in the cerebral cortex", "The spinal cord generates conscious behaviour", "The cerebellum is the only site capable of seizure discharge", "Peripheral nerves generate most epileptic events"],
                0,
                "Correct. Seizures are typically associated with cerebral cortical dysfunction.",
            ),
        ]

    if "mastitis" in lower and "herd investigations" in lower:
        return [
            q(
                "Which herd-level measure is most informative when assessing subclinical mastitis prevalence?",
                ["Bulk milk somatic cell count trends", "Packed cell volume of one cow", "Heart murmur grade in the bull", "Urine glucose concentration"],
                0,
                "Correct. Herd SCC trends are central to assessing udder health at population level.",
            ),
            q(
                "What is an important first step in investigating a mastitis problem at herd level?",
                ["Review milking routine, housing, records, and case patterns", "Treat every cow empirically without records", "Focus only on teat colour", "Ignore bacteriology and management factors"],
                0,
                "Correct. Herd investigation should combine management review with case data.",
            ),
        ]

    if "informed consent" in lower or "costs, benefits, limitations, uncertainties" in lower or "care options" in lower or "owner" in lower and "decision" in lower:
        return choose_variant(
            title + lower,
            [
                [
                    q(
                        "Which feature of a consultation best supports informed owner choice?",
                        ["Clear explanation of risks, benefits, costs, limitations, and alternatives", "Only the clinician's preferred option", "Avoiding discussion of uncertainty", "Discussing treatment without checking owner understanding"],
                        0,
                        "Correct. Informed decision-making depends on balanced explanation of options and constraints.",
                    ),
                    q(
                        "Why should realistic alternatives be discussed with an owner?",
                        ["Different options may better fit the animal's needs and the owner's circumstances", "Alternatives are only relevant in legal disputes", "Discussing alternatives undermines consent", "Only one option should ever be mentioned"],
                        0,
                        "Correct. Valid consent requires options to be discussed in context.",
                    ),
                ],
                [
                    q(
                        "What must an owner understand before consent to a treatment option can be considered informed?",
                        ["Likely benefits, important risks, practical limits, and available alternatives", "Only the best-case outcome", "The clinician's personal preference", "The invoice total alone"],
                        0,
                        "Correct. Informed consent depends on understanding more than just the preferred plan.",
                    ),
                    q(
                        "Why should costs and care commitments be part of treatment discussions?",
                        ["They influence whether a plan is realistic and acceptable for that owner and animal", "They should only be mentioned after treatment is finished", "They are irrelevant if the diagnosis is correct", "Discussing them invalidates consent"],
                        0,
                        "Correct. Practical commitments are part of real-world decision-making.",
                    ),
                ],
                [
                    q(
                        "Which communication approach best supports owner choice between care options?",
                        ["Balanced discussion of benefits, risks, uncertainties, and alternatives", "Presenting only one option as mandatory", "Avoiding any mention of complications", "Using technical language without checking understanding"],
                        0,
                        "Correct. Owners need balanced understandable information to choose properly.",
                    ),
                    q(
                        "Why should uncertainty be addressed openly when discussing case options?",
                        ["Because it affects expectations, consent, and shared planning", "Because uncertainty should only be discussed after referral", "Because owners must not hear about uncertainty", "Because uncertainty removes the need to discuss alternatives"],
                        0,
                        "Correct. Uncertainty is part of honest and useful case communication.",
                    ),
                ],
            ],
        )

    if "summary of product characteristics" in lower or ("cascade" in lower and "food" in lower) or ("withdrawal period" in lower and "food" in lower):
        return [
            q(
                "When prescribing in food-producing animals, what legal point must be checked before treatment?",
                ["That medicine choice and any withdrawal period are compliant for the intended food use", "Only whether the owner prefers injections", "Only whether the animal is easy to restrain", "Whether the patient has a cardiac murmur"],
                0,
                "Correct. Food-animal prescribing must consider legality and withdrawal implications.",
            ),
            q(
                "What is the purpose of the prescribing cascade in food animals?",
                ["To guide lawful medicine choice when no directly authorised product is suitable", "To avoid keeping treatment records", "To remove withdrawal periods", "To permit any human medicine without restriction"],
                0,
                "Correct. The cascade provides a lawful framework for alternative prescribing.",
            ),
        ]

    if "nociception" in lower or "pain assessment" in lower or "acute and chronic pain" in title_lower or "analgesia" in title_lower:
        return [
            q(
                "Which statement best distinguishes nociception from pain?",
                ["Nociception is neural processing of noxious stimuli, whereas pain is the conscious unpleasant experience associated with actual or potential tissue damage", "Pain is purely spinal and nociception is always emotional", "Nociception occurs only in anaesthetised animals", "Pain and nociception are identical terms with no clinical distinction"],
                0,
                "Correct. Nociception and pain are related but not identical concepts.",
            ),
            q(
                "Why is pain scoring important in veterinary patients?",
                ["It helps recognition, monitoring, and adjustment of analgesic plans", "It replaces clinical examination", "It is only useful in research animals", "It has no role once surgery is finished"],
                0,
                "Correct. Pain scoring supports recognition and ongoing treatment decisions.",
            ),
        ]

    if "problem list" in lower:
        return choose_variant(
            title + lower,
            [
                [
                    q(
                        "Which patient finding should appear on the problem list before any diagnosis is assigned?",
                        ["Observed weight loss", "Hyperadrenocorticism", "Lymphoma", "Pyelonephritis"],
                        0,
                        "Correct. A problem list records patient findings; differentials are diagnostic possibilities.",
                    ),
                    q(
                        "Why is a problem list useful in clinical reasoning?",
                        ["It organises case findings before differentials are prioritised", "It replaces the history", "It is only used after a final diagnosis is reached", "It should contain only confirmed diseases"],
                        0,
                        "Correct. Problem lists structure the case before diagnostic reasoning progresses.",
                    ),
                ],
                [
                    q(
                        "Which of the following is most appropriate to write on a problem list first?",
                        ["Tachypnoea", "Pneumonia", "Heart failure", "Urolithiasis"],
                        0,
                        "Correct. A problem list should start with patient findings, not assumed diagnoses.",
                    ),
                    q(
                        "What is the main benefit of refining a problem list during a case?",
                        ["It sharpens which findings need explanation and guides better differentials", "It removes the need for examination", "It proves the diagnosis automatically", "It should only be done once at the start"],
                        0,
                        "Correct. A refined problem list improves the quality of later reasoning.",
                    ),
                ],
                [
                    q(
                        "A problem list should mainly contain:",
                        ["Abnormal findings and key case features", "Only confirmed disease names", "Only owner opinions", "Only laboratory test names"],
                        0,
                        "Correct. Problem lists are built from relevant findings rather than final diagnoses.",
                    ),
                    q(
                        "Why should prioritisation be applied to the problem list?",
                        ["Some problems are more urgent, dangerous, or explanatory than others", "All problems are always equally important", "Prioritisation is only for referral hospitals", "It should only be done after treatment starts"],
                        0,
                        "Correct. Prioritisation helps focus safe and efficient reasoning.",
                    ),
                ],
            ],
        )

    if "approach a clinical case in a logical and stepwise manner" in lower:
        return choose_variant(
            title + lower,
            [
                [
                    q(
                        "What should be done first in a new clinical reasoning case?",
                        ["Identify the key problems from the history and examination", "Choose a treatment before defining the problem", "Ignore the signalment", "Assume the previous case had the same diagnosis"],
                        0,
                        "Correct. Good clinical reasoning starts with defining the problem list.",
                    ),
                    q(
                        "Why should additional information sources be appraised rather than accepted uncritically in a case?",
                        ["Evidence quality and relevance vary", "All sources are equally reliable", "Only textbooks can contain useful information", "External sources remove the need for reasoning"],
                        0,
                        "Correct. Clinical reasoning depends on judging the quality and relevance of information.",
                    ),
                ],
                [
                    q(
                        "When faced with a new case, what should usually happen before treatment options are chosen?",
                        ["The available findings should be organised into a clear problem list", "A diagnosis should be guessed immediately", "The rarest disease should be assumed first", "Owner finances should replace examination"],
                        0,
                        "Correct. Organising findings is a key early step in case reasoning.",
                    ),
                    q(
                        "Why is a stepwise approach useful in clinical reasoning?",
                        ["It reduces the risk of skipping important findings or jumping too quickly to one diagnosis", "It makes uncertainty impossible", "It guarantees the first differential is correct", "It only matters in written exams"],
                        0,
                        "Correct. Stepwise reasoning helps avoid premature closure and missed information.",
                    ),
                ],
                [
                    q(
                        "What should guide the order of investigation in a new clinical case?",
                        ["The urgency and relevance of the problems identified", "Only the easiest test available", "Only the owner's preferred diagnosis", "The order lectures were taught"],
                        0,
                        "Correct. Investigations should follow the clinical priorities of the case.",
                    ),
                    q(
                        "Why should independent learning still be evidence-based in a case discussion?",
                        ["Because not all information sources are equally reliable or applicable", "Because clinical cases never need outside information", "Because only social media updates matter", "Because any source is acceptable if it is recent"],
                        0,
                        "Correct. Good case reasoning depends on appraising evidence quality.",
                    ),
                ],
            ],
        )

    if "major anatomical structures of the equine upper respiratory tract" in lower or "identify and name the major anatomical structures" in lower:
        return [
            q(
                "Which of the following belongs to the equine upper respiratory tract?",
                ["Guttural pouch", "Alveolus", "Mitral valve", "Renal pelvis"],
                0,
                "Correct. The guttural pouch is part of the equine upper respiratory tract.",
            ),
            q(
                "Which structure lies within the upper rather than lower respiratory tract of the horse?",
                ["Larynx", "Alveolar sac", "Terminal bronchiole", "Pulmonary capillary bed"],
                0,
                "Correct. The larynx is part of the upper respiratory tract.",
            ),
        ]

    if "ethmoid turbinates" in lower or "nasal passage anatomy" in lower:
        return [
            q(
                "Where are the ethmoid turbinates located in the horse?",
                ["Caudally in the nasal cavity near the ethmoid region", "Within the tracheal bifurcation", "Inside the guttural pouch only", "Within the pleural space"],
                0,
                "Correct. The ethmoid region lies caudally within the nasal cavity.",
            ),
            q(
                "Why is nasal passage anatomy clinically important in the horse?",
                ["It influences airflow and interpretation of nasal or sinus disease", "It only affects renal drainage", "It has no relation to endoscopy", "It is relevant only after thoracotomy"],
                0,
                "Correct. Nasal anatomy is important for airflow and disease localisation.",
            ),
        ]

    if "paranasal sinuses" in lower:
        return [
            q(
                "Which paired structure is part of the equine paranasal sinus system?",
                ["Frontal sinus", "Pleural recess", "Renal pelvis", "Pericardial sac"],
                0,
                "Correct. The frontal sinus is part of the equine paranasal sinus system.",
            ),
            q(
                "Why are equine cheek teeth relevant to sinus disease?",
                ["Some sinus compartments are closely related to tooth roots", "The sinuses are completely separate from the dentition", "Sinus disease cannot involve dental structures", "Cheek teeth affect only the lower airway"],
                0,
                "Correct. Dental disease can contribute to sinus pathology because of close anatomical relationships.",
            ),
        ]

    if "guttural pouches" in lower and title_lower != "equine respiratory 2: disorders of the urt - part a":
        return [
            q(
                "The equine guttural pouch is best described as a diverticulum of which structure?",
                ["Auditory tube", "Trachea", "Oesophagus", "Pleural cavity"],
                0,
                "Correct. The guttural pouches are auditory tube diverticula.",
            ),
            q(
                "Why are guttural pouches clinically important in the horse?",
                ["Important vessels and nerves lie closely associated with them", "They are functionless sacs with no major clinical importance", "They are part of the lower airway only", "They contain the main gas-exchange surfaces of the lung"],
                0,
                "Correct. Their close relationship to key vessels and nerves gives them major clinical relevance.",
            ),
        ]

    if ("soft palate and larynx" in lower or "obligate nasal breathing" in lower) and title_lower != "equine respiratory 2: disorders of the urt - part a":
        return [
            q(
                "Why is the relationship between the soft palate and larynx clinically important in the horse?",
                ["It underlies obligate nasal breathing and some upper airway disorders", "It determines glomerular filtration rate", "It only affects tooth eruption", "It is separate from endoscopic assessment"],
                0,
                "Correct. This anatomical relationship is key to equine upper airway function.",
            ),
            q(
                "What is meant by the horse being an obligate nasal breather?",
                ["Normal airflow is through the nasal passages rather than oral breathing", "The horse can breathe equally well through mouth and nose", "The horse breathes only through the guttural pouch", "The horse stops breathing when the mouth is open"],
                0,
                "Correct. Horses normally rely on nasal airflow because of their airway anatomy.",
            ),
        ]

    if (("endoscopic images" in lower and "larynx" in lower) or "cartilages of the equine larynx" in lower) and title_lower != "equine respiratory 2: disorders of the urt - part a":
        return [
            q(
                "Which cartilage is paired and forms much of the framework involved in arytenoid movement?",
                ["Arytenoid cartilage", "Cricoid cartilage", "Thyroid gland", "Epiglottic ligament"],
                0,
                "Correct. The arytenoid cartilages are paired and important in laryngeal function.",
            ),
            q(
                "Why is recognising laryngeal anatomy on endoscopy important?",
                ["It helps identify dynamic and structural upper airway disease", "It only matters during abdominal surgery", "It replaces all clinical examination", "It is separate from respiratory noise investigation"],
                0,
                "Correct. Endoscopic anatomy is central to recognising upper airway disorders.",
            ),
        ]

    if "pharyngeal and laryngeal disorders" in lower or "common disorders of the pharynx and larynx" in lower:
        return [
            q(
                "Which disorder is a recognised dynamic upper airway problem in horses?",
                ["Dorsal displacement of the soft palate", "Patent ductus arteriosus", "Glomerulonephritis", "Cranial cruciate rupture"],
                0,
                "Correct. Dorsal displacement of the soft palate is a classic equine upper airway disorder.",
            ),
            q(
                "Which diagnostic technique is especially useful for direct visual assessment of the upper respiratory tract?",
                ["Endoscopy", "Urine dipstick", "Bone marrow aspirate", "Electroretinography"],
                0,
                "Correct. Endoscopy is central to visual assessment of equine upper airway disease.",
            ),
        ]

    if "teats and udder" in lower:
        return [
            q(
                "Which condition is an important differential when examining a teat lesion in a dairy cow?",
                ["Teat papilloma", "Cranial cruciate rupture", "Corneal ulcer", "Intervertebral disc extrusion"],
                0,
                "Correct. Teat papilloma is a recognised teat condition.",
            ),
            q(
                "Why is recognising non-mastitis teat and udder disease important?",
                ["These conditions can affect milking, predispose to infection, and alter management decisions", "They are always cosmetic only", "They never affect milk harvest", "They are only relevant after culling"],
                0,
                "Correct. Teat and udder lesions can impair function and influence mastitis risk.",
            ),
        ]

    if "injectable agents" in lower and "mechanism of action" in lower:
        return [
            q(
                "Ketamine produces anaesthesia primarily through antagonism of which receptor?",
                ["NMDA receptor", "Muscarinic M2 receptor", "Beta-1 adrenergic receptor", "Aldosterone receptor"],
                0,
                "Correct. Ketamine is primarily an NMDA receptor antagonist.",
            ),
            q(
                "Which injectable anaesthetic acts mainly by enhancing GABA-mediated inhibition and is commonly used for induction in dogs and cats?",
                ["Propofol", "Atropine", "Furosemide", "Amoxicillin"],
                0,
                "Correct. Propofol acts through GABAergic mechanisms and is widely used for induction.",
            ),
        ]

    if "pharmacokinetics and pharmacodynamics" in lower and "injectable anaesthetics" in lower:
        return [
            q(
                "Which feature most strongly influences how quickly an IV induction agent takes effect after injection?",
                ["Delivery to the brain via circulation", "Urinary pH only", "Fibre content of the last meal", "Bone mineral density"],
                0,
                "Correct. Onset of IV anaesthesia depends heavily on rapid delivery to the CNS.",
            ),
            q(
                "Why is cumulative dosing relevant when repeated boluses of some injectable anaesthetics are given?",
                ["Redistribution and metabolism may become insufficient to prevent prolonged recovery", "The drug becomes a local anaesthetic only", "Repeated doses stop crossing the blood-brain barrier", "All repeated doses become inactive immediately"],
                0,
                "Correct. Repeated dosing can prolong effects when redistribution and clearance are exceeded.",
            ),
        ]

    if "propofol, alfaxalone and ketamine" in lower and "ideal injectable" in lower:
        return [
            q(
                "Which property would be closest to the ideal injectable anaesthetic agent?",
                ["Rapid smooth induction and recovery with minimal cardiopulmonary depression", "Marked cumulative effects with every bolus", "Severe tissue irritation on injection", "No dose-response relationship"],
                0,
                "Correct. The ideal agent would be controllable, smooth, and physiologically sparing.",
            ),
            q(
                "Which statement best compares ketamine with propofol and alfaxalone?",
                ["Ketamine tends to preserve some reflexes and has dissociative properties", "Ketamine is an inhalational agent", "Propofol is a local anaesthetic only", "Alfaxalone is an alpha-2 agonist"],
                0,
                "Correct. Ketamine is a dissociative anaesthetic with different clinical properties.",
            ),
        ]

    if "major unwanted effects of propofol, alfaxalone and ketamine" in lower:
        return [
            q(
                "What is a major dose-related unwanted effect of propofol during induction?",
                ["Respiratory depression or apnoea", "Profound diuresis", "Corneal mineralisation", "Immediate osteoarthritis"],
                0,
                "Correct. Propofol can cause marked respiratory depression, especially if given rapidly.",
            ),
            q(
                "Which adverse feature is particularly associated with ketamine if used without appropriate co-medication?",
                ["Poor muscle relaxation and rough recovery", "Severe urothelial necrosis", "Loss of all sympathetic tone", "Permanent suppression of salivation"],
                0,
                "Correct. Ketamine can produce poor relaxation and dysphoric recovery when used alone.",
            ),
        ]

    if "ideal properties of an inhalational agent" in lower:
        return [
            q(
                "Which property would make an inhalational anaesthetic easier to adjust rapidly during anaesthesia?",
                ["Low blood-gas solubility", "High molecular weight alone", "High pungency", "Very slow alveolar uptake"],
                0,
                "Correct. Low blood-gas solubility is associated with faster induction and recovery changes.",
            ),
            q(
                "What is an important ideal property of an inhalational anaesthetic used clinically?",
                ["Predictable control of anaesthetic depth with minimal metabolism", "Marked environmental persistence in every setting", "Severe airway irritation", "Requirement for IM administration"],
                0,
                "Correct. Good control and limited metabolism are desirable properties.",
            ),
        ]

    if "minimum alveolar concentration" in lower or "blood/gas partition coefficient" in lower:
        return [
            q(
                "What does MAC represent for an inhalational anaesthetic?",
                ["The alveolar concentration preventing purposeful movement in 50% of subjects to a noxious stimulus", "The dose required to cause apnoea in every patient", "The percentage of anaesthetic metabolised by the liver", "The amount absorbed by soda lime"],
                0,
                "Correct. MAC is the standard measure of inhalational anaesthetic potency.",
            ),
            q(
                "What does a lower blood-gas partition coefficient generally indicate?",
                ["More rapid equilibration and faster changes in anaesthetic depth", "Greater potency than MAC", "Higher airway irritation", "Greater dependence on renal elimination"],
                0,
                "Correct. Lower blood-gas solubility is associated with faster onset and recovery changes.",
            ),
        ]

    if "factors that affect mac" in lower:
        return [
            q(
                "Which factor generally reduces MAC in a patient under anaesthesia?",
                ["Concurrent opioid or sedative administration", "Hyperthermia and excitement", "Severe pain untreated", "Young age in every species"],
                0,
                "Correct. Sedatives and analgesics commonly reduce inhalant requirement.",
            ),
            q(
                "Why is MAC useful clinically?",
                ["It helps compare inhalant potency and anaesthetic requirement", "It predicts exact recovery time in all patients", "It measures oxygen carrying capacity", "It replaces patient monitoring"],
                0,
                "Correct. MAC is a useful benchmark of potency and inhalant need.",
            ),
        ]

    if "roentgen signs" in lower:
        return [
            q(
                "Which of the following is one of the classic Roentgen signs used in radiographic interpretation?",
                ["Number", "Heart rate", "Body condition score", "Capillary refill time"],
                0,
                "Correct. The Roentgen signs include number, size, shape, opacity, location, and margins.",
            ),
            q(
                "Which Roentgen sign is being described when a lesion is recorded as more radiopaque than surrounding tissue?",
                ["Opacity", "Location", "Shape", "Number"],
                0,
                "Correct. Opacity describes radiographic density.",
            ),
        ]

    if "ultrasound image" in lower:
        return [
            q(
                "Which term correctly describes a structure that appears black on ultrasound because it contains fluid?",
                ["Anechoic", "Hyperechoic", "Radiopaque", "Lucent"],
                0,
                "Correct. Fluid-filled structures are typically anechoic.",
            ),
            q(
                "How should a highly reflective structure usually be described on ultrasound?",
                ["Hyperechoic", "Hypoechoic", "Anisotropic", "Isodense"],
                0,
                "Correct. Bright, strongly reflective structures are described as hyperechoic.",
            ),
        ]

    if "pre-operative fasting" in lower:
        return [
            q(
                "What is the main reason for fasting a dog before general anaesthesia?",
                ["To reduce the risk of regurgitation and aspiration", "To increase MAC", "To prevent venous access", "To improve platelet count"],
                0,
                "Correct. Fasting is primarily aimed at reducing regurgitation and aspiration risk.",
            ),
            q(
                "Why should fasting recommendations be evidence-based rather than excessive in duration?",
                ["Overlong fasting may create avoidable metabolic and welfare costs without extra benefit", "Longer fasting always eliminates anaesthetic risk", "Starvation improves all drug metabolism", "It removes the need for pre-anaesthetic assessment"],
                0,
                "Correct. Excessive fasting can be harmful and is not automatically safer.",
            ),
        ]

    if "cat bite" in lower:
        return [
            q(
                "What advice is important after a cat bite to the hand sustained in practice?",
                ["Seek prompt medical assessment because deep infection can develop quickly", "Wait several days before cleaning it", "Close the wound immediately with tissue glue", "Ignore it if the bite was from a healthy-looking cat"],
                0,
                "Correct. Cat bites can seed deep infection and need prompt assessment.",
            ),
            q(
                "Why are cat bites particularly concerning compared with some superficial scratches?",
                ["Their sharp teeth can inoculate bacteria deeply into tissue", "They are always sterile", "They never penetrate tendon sheaths", "They cannot infect joints"],
                0,
                "Correct. Cat teeth can create deep puncture wounds that trap bacteria.",
            ),
        ]

    if "lateral stifle radiograph identify" in lower:
        return [
            q(
                "On a lateral stifle radiograph, which structure lies cranial to the distal femur within the quadriceps mechanism?",
                ["Patella", "Fibular head", "Calcaneus", "Obturator foramen"],
                0,
                "Correct. The patella is seen cranial to the distal femur on the lateral view.",
            ),
            q(
                "Which radiolucent structure is commonly visible just caudal to the patellar tendon on a lateral stifle radiograph?",
                ["Infrapatellar fat pad", "Talus", "Medullary cavity of the tibia only", "Tarsal sheath"],
                0,
                "Correct. The infrapatellar fat pad is an important landmark on the lateral stifle view.",
            ),
        ]

    if "craniocaudal stifle radiograph identify" in lower:
        return [
            q(
                "On a craniocaudal stifle radiograph, which small bone projects laterally from the proximal crus?",
                ["Head of the fibula", "Patella", "Medial fabella", "Calcaneus"],
                0,
                "Correct. The fibular head is seen laterally on the proximal crus.",
            ),
            q(
                "Which structure is located centrally on the cranial aspect of the proximal tibia on a craniocaudal stifle view?",
                ["Tibial tuberosity", "Lesser trochanter", "Acetabulum", "Olecranon"],
                0,
                "Correct. The tibial tuberosity is a key cranial landmark on the proximal tibia.",
            ),
        ]

    if "tissue encountered during a stifle surgery" in lower:
        return [
            q(
                "Which tissue layer typically requires the longest healing time after stifle surgery?",
                ["Bone", "Subcutaneous fat", "Skin only", "Synovial fluid"],
                0,
                "Correct. Bone healing takes longer than closure of superficial soft tissues.",
            ),
            q(
                "Which suture property is often desirable for deep fascial closure in orthopaedic surgery?",
                ["Adequate tensile strength for the healing period", "Rapid loss of strength within hours", "Complete tissue reactivity as the goal", "Use only skin staples in all layers"],
                0,
                "Correct. Fascial closure needs a material that retains strength long enough for healing.",
            ),
        ]

    if "penicillins and cephalosporins belong to" in lower:
        return [
            q(
                "Penicillins and cephalosporins belong to which antibacterial class?",
                ["Beta-lactams", "Aminoglycosides", "Tetracyclines", "Macrolides"],
                0,
                "Correct. Both groups are beta-lactam antibacterials.",
            ),
            q(
                "What bacterial target is shared by beta-lactam drugs?",
                ["Cell wall synthesis", "DNA gyrase", "30S ribosome only", "Folate synthesis only"],
                0,
                "Correct. Beta-lactams inhibit bacterial cell wall synthesis.",
            ),
        ]

    if "x-ray machine" in lower or "radiographic view" in lower:
        return [
            q(
                "What is the first priority when positioning a patient for a radiographic view?",
                ["Correct alignment of the anatomy of interest with radiation safety maintained", "Use the highest exposure possible", "Avoid all restraint aids", "Keep the collimator fully open"],
                0,
                "Correct. Positioning and radiation safety are both fundamental.",
            ),
            q(
                "Why is collimation important during radiography?",
                ["It reduces scatter and improves image quality while limiting unnecessary exposure", "It prevents the need for positioning", "It increases motion blur deliberately", "It replaces the need for PPE"],
                0,
                "Correct. Good collimation improves image quality and safety.",
            ),
        ]

    if "ultrasound transducer" in lower or "imaging planes" in lower:
        return [
            q(
                "How can the operator obtain a transverse ultrasound plane from a longitudinal one?",
                ["Rotate the transducer by about 90 degrees", "Increase the depth only", "Turn off the gain", "Switch from contact gel to alcohol"],
                0,
                "Correct. Rotating the probe changes the imaging plane.",
            ),
            q(
                "What probe movement best describes sliding the transducer to sample adjacent tissue without changing its orientation?",
                ["Translation", "Rocking", "Rotation", "Compression only"],
                0,
                "Correct. Translation means moving the probe across the skin surface.",
            ),
        ]

    if "cellular changes and responses to injury" in lower or "cell death" in lower or "intracellular calcium" in lower:
        return [
            q(
                "What is a common consequence of sustained intracellular calcium overload during cell injury?",
                ["Activation of destructive enzymes such as phospholipases and proteases", "Immediate restoration of membrane integrity", "Guaranteed reversible change only", "Inhibition of all mitochondrial effects"],
                0,
                "Correct. Calcium overload activates enzymes that damage membranes and organelles.",
            ),
            q(
                "Which change best indicates progression from reversible injury toward irreversible cell damage?",
                ["Severe membrane damage with inability to restore homeostasis", "Transient mild cell swelling only", "Short-lived glycogen depletion alone", "Temporary vasodilation without cell injury"],
                0,
                "Correct. Loss of membrane integrity and irreversible homeostatic failure are key features of lethal injury.",
            ),
        ]

    if "fertility work in cattle is so important" in lower:
        return [
            q(
                "Poor fertility in a dairy herd most directly affects which outcome?",
                ["Calving interval and herd profitability", "Hoof horn colour", "Corneal reflexes", "Abomasal pH only"],
                0,
                "Correct. Fertility performance strongly affects calving interval, output, and profitability.",
            ),
            q(
                "Why is fertility also a sustainability issue in cattle systems?",
                ["Poor reproductive efficiency increases resources used per productive animal outcome", "Fertility has no effect on resource use", "Only genetics matter for sustainability", "It affects sustainability only in bulls"],
                0,
                "Correct. Reduced reproductive efficiency can increase wasted inputs and lower system efficiency.",
            ),
        ]

    if "which cows are examined, when and why" in lower:
        return [
            q(
                "Which group of cows is commonly prioritised during routine fertility visits?",
                ["Eligible cows needing pregnancy diagnosis or postpartum reproductive assessment", "Only calves under one month old", "Only dry cows with no reproductive history", "Only the farm's highest milk yielders regardless of stage"],
                0,
                "Correct. Fertility work focuses on cows where examination can inform breeding and postpartum decisions.",
            ),
            q(
                "Why is timing of reproductive examination important in herd fertility work?",
                ["The stage after calving or breeding affects what findings are normal and what decisions are appropriate", "It has no effect on interpretation", "It matters only in beef bulls", "It only changes hoof trimming schedules"],
                0,
                "Correct. Timing relative to breeding and calving is central to interpretation.",
            ),
        ]

    if "undertake a fertility examination" in lower:
        return [
            q(
                "Which finding is commonly assessed during a bovine fertility examination?",
                ["Uterine involution and ovarian structures", "Cranial drawer motion", "Corneal fluorescein uptake", "Carpal flexion angle only"],
                0,
                "Correct. Fertility examinations focus on the reproductive tract and its stage-related changes.",
            ),
            q(
                "What is the value of combining history with rectal palpation or ultrasonography in fertility work?",
                ["It improves interpretation of reproductive status and likely next actions", "It makes examination findings irrelevant", "It removes the need to know breeding dates", "It is only useful in bulls"],
                0,
                "Correct. Reproductive findings are most useful when interpreted alongside the history.",
            ),
        ]

    if "different stages of gestation" in lower:
        return [
            q(
                "Which structure is a useful ultrasonographic marker of pregnancy in bovine reproductive examinations?",
                ["Placentomes or a visible fetus depending on stage", "The accessory carpal bone", "The common calcanean tendon", "The optic disc"],
                0,
                "Correct. Gestational assessment relies on stage-appropriate reproductive findings such as placentomes and fetal structures.",
            ),
            q(
                "Why do findings differ with stage of gestation?",
                ["Fetal size, uterine position, and palpable or visible structures change as pregnancy advances", "Pregnancy findings are identical throughout gestation", "Gestation only changes milk colour", "Only vaginal findings change with time"],
                0,
                "Correct. Normal gestational anatomy changes over time and alters examination findings.",
            ),
        ]

    if "basics of ultrasound scanning" in lower:
        return [
            q(
                "In bovine fertility work, ultrasonography is especially useful for assessing which structures?",
                ["Uterus, ovaries, and pregnancy status", "Heart valves only", "Distal limb tendons only", "External ear canals"],
                0,
                "Correct. Reproductive ultrasound is used to assess uterine and ovarian status and pregnancy.",
            ),
            q(
                "Compared with palpation alone, what is a key advantage of ultrasonography in fertility work?",
                ["It allows direct visualisation of fluid, follicles, luteal tissue, and early pregnancy structures", "It removes the need for hygiene", "It is only useful after calving", "It cannot assess ovarian structures"],
                0,
                "Correct. Ultrasound provides visual information not available from palpation alone.",
            ),
        ]

    if "reproductive hormone profiles" in lower or "follicular waves" in lower:
        return [
            q(
                "During a normal bovine oestrous cycle, which structure is the main source of progesterone after ovulation?",
                ["Corpus luteum", "Dominant follicle", "Endometrium", "Pituitary gland"],
                0,
                "Correct. Progesterone is mainly produced by the corpus luteum after ovulation.",
            ),
            q(
                "What best describes a follicular wave in the cow?",
                ["A coordinated emergence and growth of a cohort of follicles, from which one may become dominant", "Continuous growth of a single follicle with no regression", "Random ovulation of all follicles at once", "A uterine contraction pattern before calving"],
                0,
                "Correct. Follicular waves involve cohort emergence and selection of dominance.",
            ),
        ]

    if "annual reproductive cycle" in lower or "puberty" in lower:
        return [
            q(
                "What defines puberty in a female animal?",
                ["The onset of reproductive cyclicity with the ability to ovulate and potentially conceive", "The first visible mammary gland only", "The point at which growth stops completely", "The first vaccination date"],
                0,
                "Correct. Puberty is the onset of reproductive maturity and cyclicity.",
            ),
            q(
                "Why is knowledge of the annual reproductive cycle clinically useful?",
                ["It helps interpret when breeding activity and normal reproductive findings are expected", "It only matters in orthopaedics", "It has no effect on fertility planning", "It replaces pregnancy diagnosis"],
                0,
                "Correct. Seasonality and cyclicity influence reproductive management and interpretation.",
            ),
        ]

    if "signs of oestrus" in lower or "oestrous detection" in lower or "inseminate a cow" in lower:
        return [
            q(
                "Which sign is most classically associated with standing oestrus in cattle?",
                ["Standing to be mounted", "Marked bradycardia", "Profuse haematuria", "Acute recumbency"],
                0,
                "Correct. Standing to be mounted is a classic sign of true oestrus.",
            ),
            q(
                "Why is accurate oestrus detection important for AI timing?",
                ["Fertility depends on insemination being coordinated with ovulation", "AI timing is irrelevant to conception rate", "It only affects calf coat colour", "It matters only after pregnancy is confirmed"],
                0,
                "Correct. Correct timing improves the chance of successful fertilisation.",
            ),
        ]

    if "reproductive efficiency" in lower:
        return [
            q(
                "What is a practical consequence of poor reproductive efficiency in livestock systems?",
                ["Reduced output per unit input and poorer herd productivity", "Improved sustainability automatically", "Shorter calving interval with no intervention", "Lower need for disease control"],
                0,
                "Correct. Poor reproductive efficiency wastes time and resources and reduces output.",
            ),
            q(
                "Why is reproductive efficiency closely linked to sustainable livestock production?",
                ["It influences the amount of feed, labour, and emissions per productive outcome", "It affects only cosmetic traits", "It has no bearing on replacement rate", "It matters only in companion animals"],
                0,
                "Correct. Efficient reproduction improves biological and economic efficiency.",
            ),
        ]

    if "bull" in lower and "reproductive status" in lower:
        return [
            q(
                "Why should a bull's reproductive status be assessed before the breeding season?",
                ["A subfertile bull can markedly reduce herd fertility despite normal libido", "Bull fertility has little effect on herd conception", "Only the cows determine breeding success", "It is only relevant after calving"],
                0,
                "Correct. One subfertile bull can have major herd-level consequences.",
            ),
            q(
                "Which part of a breeding soundness examination directly assesses semen quality?",
                ["Collection and evaluation of semen", "Thoracic radiography", "Otoscopy", "Urine sediment examination"],
                0,
                "Correct. Semen collection and assessment are core parts of breeding soundness testing.",
            ),
        ]

    if "breeding soundness examination" in lower or "semen collection" in lower:
        return [
            q(
                "Which feature is commonly assessed in a bull semen sample?",
                ["Motility and morphology", "Packed cell volume only", "Urine protein concentration", "Hoof wall thickness"],
                0,
                "Correct. Semen quality assessment commonly includes motility and morphology.",
            ),
            q(
                "Why is physical examination of the bull's reproductive tract included in breeding soundness assessment?",
                ["Structural abnormalities can impair fertility even if mating behaviour appears normal", "It is included only for legal reasons", "It replaces semen assessment", "It is irrelevant if the bull is large enough"],
                0,
                "Correct. Anatomy and semen quality both matter in fertility assessment.",
            ),
        ]

    if "brucellosis investigation" in lower or ("abortion" in lower and "infectious" in lower):
        return [
            q(
                "When investigating abortion in cattle, which broad category should always be considered alongside infectious causes?",
                ["Non-infectious causes", "Orthopaedic causes", "Cardiac arrhythmias", "Dermatological causes"],
                0,
                "Correct. Abortion differentials include both infectious and non-infectious causes.",
            ),
            q(
                "Why is sampling strategy important in abortion investigation?",
                ["Appropriate fetal, placental, and maternal samples improve diagnostic yield", "Any sample from any cow gives the same information", "Placental tissue is never useful", "Sampling only matters after the next breeding season"],
                0,
                "Correct. Correct sample selection improves the chance of reaching a diagnosis.",
            ),
        ]

    if "parturition" in lower or "dystocia" in lower or "uterine torsion" in lower:
        return [
            q(
                "What is a common cause of dystocia in cattle?",
                ["Fetal maldisposition or fetopelvic disproportion", "Routine ovulation", "Physiological milk let-down", "Normal placental attachment"],
                0,
                "Correct. Maldisposition and disproportion are classic causes of dystocia.",
            ),
            q(
                "Which sign suggests that intervention may be needed rather than simply waiting during calving?",
                ["Failure to progress through the expected stage of parturition", "Mild tail raising before calving", "Normal relaxation of pelvic ligaments", "Brief isolation from the herd alone"],
                0,
                "Correct. Lack of progress is a major warning sign in parturition management.",
            ),
        ]

    if "post-partum" in lower or "metritis" in lower or "retained foetal membranes" in lower:
        return [
            q(
                "Which postpartum problem is strongly associated with fetid uterine discharge and systemic illness in a cow?",
                ["Metritis", "Normal involution", "Physiological oestrus", "Laminitis"],
                0,
                "Correct. Metritis is associated with uterine infection and systemic effects.",
            ),
            q(
                "Why are retained fetal membranes clinically important?",
                ["They increase the risk of uterine infection and delayed reproductive recovery", "They improve fertility", "They are always a normal finding", "They prevent postpartum haemorrhage"],
                0,
                "Correct. Retained membranes predispose to postpartum reproductive disease.",
            ),
        ]

    if "cystic ovarian disease" in lower or "anoestrus" in lower or "repeat breeder" in lower:
        return [
            q(
                "Which problem is a common cause of subfertility in dairy cows?",
                ["Anoestrus", "Patent ductus arteriosus", "Cataract", "Guttural pouch mycosis"],
                0,
                "Correct. Anoestrus is a common reproductive management problem in dairy herds.",
            ),
            q(
                "A repeat breeder cow is generally defined as one that:",
                ["Fails to conceive after multiple services despite cycling and showing no obvious major abnormality", "Has calved repeatedly in one year", "Is pregnant with twins", "Shows no oestrous behaviour after puberty"],
                0,
                "Correct. Repeat breeders fail to conceive after repeated opportunities despite apparent cycling.",
            ),
        ]

    if "explain pregnancy detection in sheep" in lower:
        return [
            q(
                "Which technique is commonly used for pregnancy detection in sheep?",
                ["Ultrasonography", "Electrocardiography", "Dental charting", "Fluorescein staining"],
                0,
                "Correct. Ultrasound is widely used for pregnancy diagnosis in sheep.",
            ),
            q(
                "Why does timing matter when scanning ewes for pregnancy?",
                ["Diagnostic usefulness depends on gestational stage", "Timing never affects detection", "Pregnancy can only be detected at lambing", "Scanning is used only after abortion"],
                0,
                "Correct. The accuracy and information gained from scanning depend on stage of gestation.",
            ),
        ]

    if ("moet" in lower or "artificial insemination" in lower or " embryo transfer" in lower or " sexed semen" in lower) and "sheep" in title_lower:
        return [
            q(
                "What does artificial insemination offer in sheep breeding programmes?",
                ["Broader use of selected genetics without relying solely on natural mating", "Guaranteed litter enlargement in every ewe", "Replacement of pregnancy diagnosis", "No need for reproductive management"],
                0,
                "Correct. AI can improve access to selected genetics in breeding programmes.",
            ),
            q(
                "Why might MOET be used in a breeding programme?",
                ["To obtain multiple embryos from genetically valuable females", "To diagnose uterine prolapse", "To prevent all infectious abortion", "To measure semen motility in rams"],
                0,
                "Correct. MOET is used to multiply desirable genetics from selected females.",
            ),
        ]

    if "reproductive technologies commonly used in the cattle industry" in lower or ("sexed semen" in lower and "cattle industry" in lower):
        return [
            q(
                "Which reproductive technology allows semen from genetically selected bulls to be used without natural service?",
                ["Artificial insemination", "Thoracocentesis", "Dental prophylaxis", "Scintigraphy"],
                0,
                "Correct. Artificial insemination allows widespread use of selected sires without natural service.",
            ),
            q(
                "What is a practical advantage of sexed semen in cattle breeding?",
                ["It can increase the likelihood of producing offspring of the desired sex", "It guarantees conception in every insemination", "It replaces the need for oestrus detection", "It prevents all dystocia"],
                0,
                "Correct. Sexed semen is used to bias the sex ratio of offspring.",
            ),
        ]

    if "advanced technologies" in lower and ("sheep industry" in lower or "moet" in lower):
        return [
            q(
                "What does artificial insemination offer in sheep breeding programmes?",
                ["Broader use of selected genetics without relying solely on natural mating", "Guaranteed litter enlargement in every ewe", "Replacement of pregnancy diagnosis", "No need for reproductive management"],
                0,
                "Correct. AI can improve access to selected genetics in breeding programmes.",
            ),
            q(
                "Why might MOET be used in a breeding programme?",
                ["To obtain multiple embryos from genetically valuable females", "To diagnose uterine prolapse", "To prevent all infectious abortion", "To measure semen motility in rams"],
                0,
                "Correct. MOET is used to multiply desirable genetics from selected females.",
            ),
        ]

    if "common reproductive problems in cattle" in lower:
        return [
            q(
                "Which is a common reproductive problem affecting fertility in cattle herds?",
                ["Anoestrus", "Cataract", "Aortic stenosis", "Otitis externa"],
                0,
                "Correct. Anoestrus is a common cause of reduced reproductive performance in cattle.",
            ),
            q(
                "Why is recognising common reproductive problems early important at herd level?",
                ["It allows earlier intervention before fertility losses accumulate across the herd", "It only matters for pedigree records", "It has no effect on calving interval", "It is only relevant in beef bulls"],
                0,
                "Correct. Early recognition reduces ongoing herd-level fertility losses.",
            ),
        ]

    if "problems associated with the reproductive tract of the bull" in lower:
        return [
            q(
                "Which lesion can directly impair a bull's fertility during breeding soundness assessment?",
                ["Testicular degeneration", "Mitral insufficiency", "Corneal ulcer", "Luxating patella"],
                0,
                "Correct. Testicular degeneration can markedly impair semen quality and fertility.",
            ),
            q(
                "Why are preputial and penile abnormalities important in bull fertility assessment?",
                ["They may prevent normal service even if libido is present", "They only affect urination", "They are irrelevant if semen looks normal", "They improve breeding performance"],
                0,
                "Correct. Structural reproductive tract problems can prevent successful mating.",
            ),
        ]

    if "health and safety risks inherent in working with bulls" in lower:
        return [
            q(
                "Why are bulls considered a significant health and safety risk in practice?",
                ["They can behave unpredictably and cause severe injury", "They are always docile when handled by vets", "Their risk is limited to infectious disease only", "They cannot injure handlers if haltered"],
                0,
                "Correct. Bulls present a major risk because of size, strength, and unpredictable behaviour.",
            ),
            q(
                "Which measure best reduces risk when examining a bull?",
                ["Use appropriate facilities, escape planning, and experienced handling support", "Work alone in an open field", "Stand directly behind the bull to observe gait", "Assume a quiet bull is safe to approach from any direction"],
                0,
                "Correct. Safe facilities and planned handling are essential with bulls.",
            ),
        ]

    if "early vs late embryonic death" in lower:
        return [
            q(
                "What distinguishes embryonic death from abortion in cattle?",
                ["Embryonic death occurs earlier in gestation before fetal viability and later fetal expulsion is termed abortion", "Embryonic death occurs only after calving", "Abortion refers only to twins", "There is no clinical distinction between them"],
                0,
                "Correct. Early pregnancy loss and later abortion are distinguished by gestational stage.",
            ),
            q(
                "Why is it useful to distinguish early embryonic loss from later abortion?",
                ["The likely causes, herd impact, and investigation strategy may differ", "Both are investigated identically in every case", "Only embryonic death has infectious causes", "Only abortion affects fertility records"],
                0,
                "Correct. Timing of loss affects differentials and investigation.",
            ),
        ]

    if "iatrogenic abortion" in lower or "mummification" in lower or "maceration" in lower or "hydrops" in lower or "vaginal prolapse" in lower:
        return [
            q(
                "Administration of PGF2α to a pregnant cow is risky because it can cause:",
                ["Luteolysis and abortion", "Immediate ovarian stimulation", "Permanent anoestrus in all cases", "Only increased milk yield"],
                0,
                "Correct. PGF2α can induce luteolysis and terminate pregnancy when a functional CL is present.",
            ),
            q(
                "What is a key difference between fetal mummification and maceration?",
                ["Mummification occurs in a relatively sterile environment, whereas maceration is associated with bacterial contamination and tissue breakdown", "Mummification always causes emphysema", "Maceration means the fetus is still alive", "They are two names for the same process"],
                0,
                "Correct. The presence of contamination and tissue decomposition distinguishes maceration from mummification.",
            ),
        ]

    if "bovine herd fertility work" in lower or "fertility data recorded" in lower or "fertility expectations of a farm" in lower:
        return [
            q(
                "Which herd metric is commonly reviewed when assessing reproductive performance?",
                ["Calving interval", "Packed cell volume", "Heart rate variability", "Faecal egg count reduction test"],
                0,
                "Correct. Calving interval is a core fertility performance indicator.",
            ),
            q(
                "Why are herd-level fertility records important?",
                ["They help identify reproductive trends and guide intervention at population level", "They replace examination of any individual cow", "They are only useful after a disease outbreak", "They have no relation to herd profitability"],
                0,
                "Correct. Fertility data guide herd-level assessment and management decisions.",
            ),
        ]

    if "management of vaginal and uterine prolapse" in lower:
        return [
            q(
                "Why is a vaginal or uterine prolapse an important reproductive emergency or urgent condition?",
                ["It can compromise tissue viability, welfare, and future reproductive performance", "It is always self-correcting", "It affects only milk composition", "It never requires rapid assessment"],
                0,
                "Correct. Prolapse can quickly lead to trauma, contamination, and systemic compromise.",
            ),
            q(
                "What is a key principle when managing reproductive prolapse cases?",
                ["Protect exposed tissue and address underlying causes promptly", "Delay examination to avoid stressing the animal", "Use traction without assessment", "Ignore recurrence risk once reduced"],
                0,
                "Correct. Tissue protection and prompt management are central.",
            ),
        ]

    if "breeding plan for a mare" in lower or "manipulate a mares repro cycle" in lower:
        return [
            q(
                "Which factor is especially important when formulating a breeding plan for a mare?",
                ["The mare's reproductive status, timing, and owner constraints", "Hoof wall colour only", "Whether the mare has a heart murmur", "Rabbit vaccination status"],
                0,
                "Correct. Breeding plans depend on reproductive status, timing, and practical constraints.",
            ),
            q(
                "Which approach may be used to manipulate the mare's reproductive cycle in practice?",
                ["Hormonal management under appropriate clinical guidance", "Routine loop diuretic treatment", "Dental extraction timing", "NSAIDs as the sole breeding tool"],
                0,
                "Correct. Hormonal manipulation may be used to manage reproductive cycling in mares.",
            ),
        ]

    if "common foal conditions" in lower:
        return [
            q(
                "A weak neonatal foal with poor suck reflex should prompt concern for:",
                ["A significant neonatal problem requiring prompt assessment", "Normal post-breeding discomfort", "Expected behaviour after routine shoeing", "A stable dental condition only"],
                0,
                "Correct. Weakness and poor suck reflex in a foal are concerning clinical findings.",
            ),
            q(
                "Why is early management important in sick foals?",
                ["Neonatal deterioration can be rapid and outcomes depend on timely intervention", "Foal disease progresses too slowly to matter", "Management only matters after weaning", "All foal conditions resolve without treatment"],
                0,
                "Correct. Prompt recognition and intervention are critical in neonatal foal medicine.",
            ),
        ]

    if "diagnose lymphoma in dogs and cats" in lower:
        return [
            q(
                "Which diagnostic test commonly provides a first-line diagnosis of lymphoma from an enlarged lymph node?",
                ["Fine needle aspirate cytology", "Faecal flotation", "Electrocardiography", "Bile acids testing"],
                0,
                "Correct. Cytology from enlarged lymph nodes is often a practical first-line test for lymphoma.",
            ),
            q(
                "Why might histopathology or immunophenotyping still be useful after cytology suggests lymphoma?",
                    ["They can refine classification and prognosis", "They are not part of first-line confirmation alone", "They replace staging entirely", "They are only cosmetic investigations"],
                0,
                "Correct. Additional testing can refine diagnosis, classification, and prognostic information.",
            ),
        ]

    if "artificial intelligence" in lower and "diagnostics" in lower:
        return [
            q(
                "What is a key limitation of large language models in veterinary diagnostics?",
                ["They may generate plausible but incorrect information if not carefully checked", "They perform physical examination independently", "They replace clinical judgement entirely", "They guarantee a final diagnosis from minimal data"],
                0,
                "Correct. AI outputs require verification because confident-sounding errors can occur.",
            ),
            q(
                "What is the most appropriate role for AI tools in veterinary diagnostics?",
                ["Decision support alongside clinical judgement and source verification", "Independent replacement for the clinician", "A substitute for obtaining a history", "A way to avoid discussing uncertainty"],
                0,
                "Correct. AI is best used as an adjunct, not a replacement for clinical reasoning.",
            ),
        ]

    if "chemotherapy" in lower and "remission rates" in lower:
        return [
            q(
                "What is the main goal of chemotherapy in many veterinary lymphoma protocols?",
                ["Induction of remission", "Permanent cure in every case", "Mechanical removal of all neoplastic tissue", "Immediate pain-free euthanasia"],
                0,
                "Correct. Many protocols aim to achieve remission, not guaranteed cure.",
            ),
            q(
                "Why should remission rates be discussed with owners when planning chemotherapy?",
                ["They help set realistic expectations about likely benefit and limitations", "They guarantee individual outcome", "They are irrelevant if the drug is licensed", "They replace discussion of adverse effects"],
                0,
                "Correct. Remission statistics help frame realistic expectations and decision-making.",
            ),
        ]

    if "pricing decisions" in lower or "pricing fairly for profit" in lower:
        return [
            q(
                "Which factor strongly influences practice pricing decisions?",
                ["Costs of delivering the service and perceived value to the client", "Only the weather", "Only the clinician's favourite procedure", "The patient's coat colour"],
                0,
                "Correct. Pricing decisions depend on cost structure and value considerations.",
            ),
            q(
                "Why is fair pricing a challenge in practice management?",
                ["Prices must balance sustainability of the business with client value and access to care", "Low pricing always improves long-term sustainability", "Profit and fairness are completely separate", "Pricing never affects service provision"],
                0,
                "Correct. Pricing has to support both business viability and fair client care.",
            ),
        ]

    if "pregnancy diagnosis in the bitch" in lower:
        return [
            q(
                "Which imaging modality is commonly used to confirm pregnancy in the bitch and assess fetal viability?",
                ["Ultrasonography", "Electrocardiography", "Orthopaedic radiography only", "Fluorescein staining"],
                0,
                "Correct. Ultrasound is commonly used for pregnancy diagnosis and viability assessment.",
            ),
            q(
                "Why does timing matter when choosing a pregnancy diagnostic method in the bitch?",
                ["Different methods become informative at different gestational stages", "All methods are equally useful at all times", "Pregnancy can only be diagnosed at parturition", "Timing only matters for pseudopregnancy"],
                0,
                "Correct. The utility of methods such as ultrasound or relaxin testing depends on gestational stage.",
            ),
        ]

    if "hyperadrenocorticism" in lower and "laboratory abnormalities" in lower:
        return [
            q(
                "Which laboratory abnormality is commonly associated with canine hyperadrenocorticism?",
                ["Increased alkaline phosphatase activity", "Severe hypoglycaemia in every case", "Marked azotaemia in every case", "Profound neutropenia as the hallmark"],
                0,
                "Correct. Increased ALP is a common laboratory finding in canine hyperadrenocorticism.",
            ),
            q(
                "Why are routine laboratory abnormalities important in suspected hyperadrenocorticism?",
                    ["They can support suspicion and help assess concurrent effects of disease", "They are diagnostic on their own in every case", "They replace endocrine testing", "They sit alongside the rest of the case work-up"],
                0,
                "Correct. Routine tests help support suspicion and assess the patient more broadly.",
            ),
        ]

    if "tests used for diagnosis of hyperadrenocorticism" in lower:
        return [
            q(
                "Which test is commonly used to screen for hyperadrenocorticism in dogs?",
                ["Low-dose dexamethasone suppression test", "Schirmer tear test", "Buccal swab PCR", "Faecal egg count"],
                0,
                "Correct. The low-dose dexamethasone suppression test is commonly used in the work-up of canine hyperadrenocorticism.",
            ),
            q(
                "Why is test selection important in suspected hyperadrenocorticism?",
                ["Different tests answer different questions about diagnosis and differentiation", "Any endocrine test gives identical information", "Adrenal imaging is never useful", "Financial constraints should not influence practical planning"],
                0,
                "Correct. Different tests contribute different information to diagnosis and case planning.",
            ),
        ]

    if "management options for hyperadrenocorticism" in lower:
        return [
            q(
                "Which drug is commonly used for medical management of canine hyperadrenocorticism?",
                ["Trilostane", "Furosemide", "Ketamine", "Omeprazole"],
                0,
                "Correct. Trilostane is widely used for medical management of canine hyperadrenocorticism.",
            ),
            q(
                "Why is ongoing monitoring important after starting treatment for hyperadrenocorticism?",
                ["Response and adverse effects need reassessment over time", "Treatment outcome is fixed after the first dose", "Monitoring is only needed if the owner requests it", "The disease cannot change during treatment"],
                0,
                "Correct. Cases require monitoring to balance control and adverse effects.",
            ),
        ]

    if "dysuria" in lower or "urethral obstruction" in lower or "urolith formation" in lower or "lower urinary tract disorders" in lower:
        return [
            q(
                "What is the immediate priority in a cat with suspected urethral obstruction?",
                ["Stabilisation and relief of obstruction", "Long-term dietary planning before examination", "Routine vaccination", "Thoracic auscultation only"],
                0,
                "Correct. Obstruction is an emergency requiring prompt stabilisation and relief.",
            ),
            q(
                "Why is urinalysis useful in lower urinary tract disease work-up?",
                    ["It helps assess crystals, infection evidence, and urine characteristics relevant to the case", "It confirms every urolith type on its own", "It is not the only test needed in dysuria", "It replaces imaging in every obstructed patient"],
                0,
                "Correct. Urinalysis contributes useful information to diagnosis and case management.",
            ),
        ]

    if "equine dental pathology" in lower:
        return [
            q(
                "Which imaging finding may support equine dental disease affecting reserve crowns or apices?",
                ["Changes in tooth root or apical regions on radiographs", "Only a heart base mass", "Loss of renal corticomedullary distinction", "Pulmonary interstitial pattern"],
                0,
                "Correct. Radiographs can show important apical and reserve crown pathology.",
            ),
            q(
                "Why should radiographic dental findings be interpreted alongside the clinical presentation?",
                ["Some imaging abnormalities need clinical context to judge significance", "Radiographs alone always determine treatment", "Clinical examination is irrelevant once imaging is available", "All equine dental radiographs imply extraction"],
                0,
                "Correct. Imaging findings must be interpreted in clinical context.",
            ),
        ]

    if "apparent inconsistencies between test results and post-mortem exam" in lower:
        return [
            q(
                "Why might ante-mortem test results and post-mortem findings appear inconsistent in a disease investigation?",
                ["Test limitations, timing of disease, and lesion distribution can affect what each method detects", "One of them must always be fraudulent", "Post-mortem examination detects only viral disease", "Ante-mortem tests always identify every lesion present"],
                0,
                "Correct. Differences can reflect timing, test performance, and what each method is actually measuring.",
            ),
            q(
                "What is a sensible response when clinical tests and post-mortem findings do not fully agree?",
                ["Re-evaluate the case using sampling, timing, and test limitations as part of the interpretation", "Discard all post-mortem findings", "Assume the first test was always correct", "Ignore epidemiological context"],
                0,
                "Correct. Apparent inconsistencies should be interpreted in context, not ignored.",
            ),
        ]

    if "protect their farms from a tuberculosis (tb) breakdown" in lower:
        return [
            q(
                "Which herd-level measure helps reduce the risk of bovine TB introduction or spread?",
                ["Strengthening biosecurity around animal movements and contact risk", "Mixing purchased stock immediately without assessment", "Sharing equipment freely between high-risk groups without cleaning", "Ignoring wildlife access where relevant"],
                0,
                "Correct. Biosecurity and movement-related risk management are key parts of TB prevention.",
            ),
            q(
                "Why are practical farm management steps important in TB control even when statutory testing exists?",
                ["Testing alone does not remove all transmission risk", "Testing makes biosecurity irrelevant", "Only wildlife control matters", "TB risk cannot be influenced by farm management"],
                0,
                "Correct. Farm management and biosecurity still matter alongside formal control programmes.",
            ),
        ]

    if "likely significance of a murmur" in lower:
        return [
            q(
                "Which feature increases concern that a heart murmur may be clinically significant?",
                ["Association with abnormal clinical findings or poor performance", "Low ambient temperature alone", "Presence of hoof growth rings", "A normal appetite in an otherwise normal horse"],
                0,
                "Correct. Clinical significance depends on the murmur and the whole patient context.",
            ),
            q(
                "Why is not every murmur considered pathologic in the horse?",
                ["Some murmurs may be physiological or low significance depending on characteristics and context", "Any murmur always indicates heart failure", "Murmurs only occur during anaesthesia", "Physiological murmurs occur only in foals under sedation"],
                0,
                "Correct. Murmur significance depends on characteristics, context, and associated findings.",
            ),
        ]

    if "most likely cause(s) of an arrhythmia" in lower and "auscultation" in lower:
        return [
            q(
                "Which arrhythmia is commonly identified in horses as an irregularly irregular rhythm with no consistent P waves on ECG?",
                ["Atrial fibrillation", "Sinus rhythm", "First-degree AV block only", "Ventricular standstill in every case"],
                0,
                "Correct. Atrial fibrillation is a classic equine arrhythmia causing an irregularly irregular rhythm.",
            ),
            q(
                "Why is auscultation alone often insufficient to fully classify an arrhythmia?",
                ["ECG is usually needed to define the electrical rhythm accurately", "Arrhythmias cannot alter heart sounds", "Auscultation identifies every conduction abnormality precisely", "Rhythm diagnosis never changes case management"],
                0,
                "Correct. ECG is often required for accurate rhythm classification.",
            ),
        ]

    if "aetiology of dental disease" in lower and "small herbivores" in title_lower:
        return [
            q(
                "What is a major driver of acquired dental disease in rabbits and small herbivores?",
                ["Abnormal tooth wear relative to continuous eruption", "Failure of glomerular filtration", "Congenital heart disease", "Hyperadrenocorticism"],
                0,
                "Correct. Dental disease often reflects problems with wear of continuously growing teeth.",
            ),
            q(
                "Why is dietary fibre important in prevention of rabbit dental disease?",
                ["It promotes normal chewing and tooth wear", "It causes tooth eruption to stop", "It replaces the need for oral examination", "It only affects nail growth"],
                0,
                "Correct. Appropriate fibre intake supports normal dental wear.",
            ),
        ]

    if "diagnose the type of resorption using radiography" in lower:
        return [
            q(
                "Why are dental radiographs important when classifying feline tooth resorption?",
                ["The radiographic appearance of root structure influences whether extraction strategy changes", "Radiography only shows plaque", "Radiographs are irrelevant once the crown is damaged", "Radiography replaces oral examination entirely"],
                0,
                "Correct. Root appearance on radiographs is central to classifying resorptive lesions.",
            ),
            q(
                "Which feature on dental radiography is useful when deciding whether crown amputation may be appropriate in selected feline resorptive lesions?",
                ["Extent of root replacement resorption", "The patient's claw length", "Cardiac silhouette size", "Body condition score alone"],
                0,
                "Correct. Root replacement resorption is a key radiographic factor in treatment planning.",
            ),
        ]

    if "dental specific anaesthetic considerations" in lower:
        return [
            q(
                "What is a specific anaesthetic concern during dental procedures?",
                ["Protection of the airway from blood and lavage fluid", "Avoiding all analgesia", "Preventing urine concentration", "Inducing hypothermia intentionally"],
                0,
                "Correct. Dental work creates debris and fluid that make airway protection important.",
            ),
            q(
                "Why is positioning relevant during dental anaesthesia?",
                ["It affects airway management, fluid drainage, and operator access", "It only changes tooth colour", "It is irrelevant once an endotracheal tube is placed", "It matters only for radiography"],
                0,
                "Correct. Positioning influences airway safety and practical access during treatment.",
            ),
        ]

    if "decision making within a clinical case scenario" in lower and "dental" in title_lower:
        return [
            q(
                "What is the first step in dental case decision-making?",
                ["Interpret the oral findings and problem list before choosing treatment", "Choose extraction for every diseased tooth immediately", "Avoid charting until after treatment", "Base the plan only on the owner's preferred procedure"],
                0,
                "Correct. Dental decision-making starts with correct interpretation of examination findings.",
            ),
            q(
                "Why must dental treatment decisions be case-specific?",
                ["Severity of disease, tooth function, patient factors, and owner constraints can all alter the best plan", "Every dental lesion has the same management", "Only species determines the decision", "Radiographs never change treatment choice"],
                0,
                "Correct. Good dental planning is tailored to the individual case.",
            ),
        ]

    if "diagnosing dental disease in small herbivores" in lower:
        return [
            q(
                "Which investigation may be needed in addition to oral examination for rabbit dental disease?",
                ["Skull imaging", "ECG only", "Urine dipstick only", "Faecal flotation only"],
                0,
                "Correct. Imaging may be needed to assess cheek teeth roots and associated disease.",
            ),
            q(
                "Why can dental disease be under-recognised in small herbivores?",
                ["Clinical signs may be subtle until disease is advanced", "It always causes obvious oral bleeding immediately", "Affected animals stop eating only on the first day", "Incisor appearance always reflects cheek tooth disease perfectly"],
                0,
                "Correct. Clinical signs can be subtle and disease may be advanced before detection.",
            ),
        ]

    if "prevention rather than cure" in lower and "dental disease" in lower:
        return [
            q(
                "Why is prevention especially important in rabbit dental disease?",
                ["Many cases require ongoing management rather than complete cure", "Dental disease is always cured by one filing", "Prevention has no effect on recurrence", "Once present it cannot influence welfare"],
                0,
                "Correct. Prevention matters because many cases become chronic management problems.",
            ),
            q(
                "Which measure is most relevant to prevention of dental disease in small herbivores?",
                ["Appropriate diet and husbandry supporting normal wear", "Routine corticosteroids", "Withholding hay", "Restricting chewing activity"],
                0,
                "Correct. Diet and husbandry are central preventive measures.",
            ),
        ]

    if "only management" in lower and "dental disease" in lower:
        return [
            q(
                "Why do some rabbit dental cases require long-term management rather than cure?",
                ["Underlying conformational or chronic structural disease may persist", "All dental disease is infectious and self-limiting", "Treatment cannot improve welfare", "Management is chosen only for convenience"],
                0,
                "Correct. Chronic structural problems may make repeated management necessary.",
            ),
            q(
                "What is a realistic goal in long-term dental management cases?",
                ["Maintaining function and welfare while controlling recurrence", "Guaranteeing permanent resolution after one treatment", "Avoiding reassessment", "Stopping all feeding until teeth are normal"],
                0,
                "Correct. Long-term management aims to preserve function and welfare.",
            ),
        ]

    if "incisor dental disease and cheek tooth disease" in lower:
        return [
            q(
                "Why must incisor and cheek tooth disease be distinguished in rabbits?",
                ["Treatment strategy and prognosis can differ markedly", "They are always identical disorders", "Incisors are never clinically relevant", "Cheek tooth disease cannot be imaged"],
                0,
                "Correct. Different tooth groups may need different management approaches.",
            ),
            q(
                "Which sign is commonly associated with cheek tooth disease in rabbits?",
                ["Reduced eating with oral discomfort or secondary ocular/nasal signs", "Sudden cruciate rupture", "Cardiac tamponade", "Jaundice from bile duct obstruction"],
                0,
                "Correct. Cheek tooth disease can cause oral pain and secondary local complications.",
            ),
        ]

    if "feline chronic gingivostomatitis" in lower:
        return [
            q(
                "Which clinical feature is commonly associated with feline chronic gingivostomatitis?",
                ["Marked oral pain and inflammation", "Asymptomatic enamel thickening only", "Painless conjunctivitis only", "Renal cortical cysts only"],
                0,
                "Correct. FCGS typically causes severe oral inflammation and pain.",
            ),
            q(
                "A common treatment approach for severe feline chronic gingivostomatitis may include:",
                ["Extensive dental extraction where indicated", "Topical flea treatment alone", "Immediate insulin therapy", "Only clipping the claws"],
                0,
                "Correct. Severe cases may require extensive extraction as part of management.",
            ),
        ]

    if "surgical dental treatment options" in lower or "endodontics" in lower or "prosthodontics" in lower or "periodontal surgery" in lower:
        return [
            q(
                "Which situation most strongly supports referral for advanced dental treatment rather than routine first-opinion management?",
                ["A case requiring specialised surgical or restorative dental techniques", "A normal oral examination", "Mild plaque with no pathology", "A routine nail trim"],
                0,
                "Correct. Advanced restorative or surgical procedures may warrant referral where specialist skills or equipment are needed.",
            ),
            q(
                "What is a major reason to consider periodontal surgery in selected dental cases?",
                ["To address disease where simple cleaning alone will not restore periodontal health", "To replace oral examination", "To avoid all radiography", "To extract every tooth prophylactically"],
                0,
                "Correct. Some periodontal disease requires more than routine scale and polish.",
            ),
        ]

    if "only management" in lower and "permanent cure" in lower:
        return [
            q(
                "Why might some dental cases in small herbivores be managed rather than cured permanently?",
                ["Underlying conformational or chronic pathology may predispose to recurrence", "Because treatment is never attempted", "Because dental disease is always self-limiting", "Because recurrence is impossible once a tooth is trimmed"],
                0,
                "Correct. Chronic underlying problems may mean repeated management is more realistic than cure.",
            ),
            q(
                "In a long-term management case, what is the main clinical goal?",
                ["Maintain welfare and function over time", "Guarantee permanent resolution after one treatment", "Avoid reassessment completely", "Stop all chewing activity"],
                0,
                "Correct. In chronic cases the aim is sustained function and welfare.",
            ),
        ]

    if "decision making within a clinical case scenario" in lower:
        return [
            q(
                "In a dental case scenario, what should guide the treatment plan most strongly?",
                ["Recorded oral findings together with patient and owner factors", "The most invasive option by default", "Only the age of the patient", "Only the clinician's personal preference"],
                0,
                "Correct. Dental case decisions should be based on findings, patient needs, and practical constraints.",
            ),
            q(
                "Why is a structured case approach useful in dentistry?",
                ["It helps translate examination findings into justified treatment decisions", "It removes the need for dental charting", "It makes radiography unnecessary", "It means every painful tooth must be managed identically"],
                0,
                "Correct. A structured approach links findings to rational treatment choices.",
            ),
        ]

    if "oral examination process" in lower:
        return [
            q(
                "What is the purpose of a systematic oral examination process?",
                ["To identify disease consistently and record findings for treatment planning", "To replace dental charting", "To avoid examining soft tissues", "To assess only visible incisors"],
                0,
                "Correct. A structured oral exam helps avoid missed lesions and supports planning.",
            ),
            q(
                "Why should the whole oral cavity be examined rather than only the obvious lesion?",
                ["Multiple dental or oral diseases may coexist", "Only one lesion can ever be present", "Soft tissues are irrelevant in dentistry", "Radiography makes oral examination unnecessary"],
                0,
                "Correct. Complete examination is important because multiple lesions may be present.",
            ),
        ]

    if "anaesthetic considerations" in lower and "dental" in title_lower:
        return [
            q(
                "Why is airway protection especially important during dental procedures?",
                ["Water, debris, and blood may enter the airway during treatment", "Dental procedures do not affect the airway", "Airway protection only matters in horses", "Endotracheal tubes prevent analgesia"],
                0,
                "Correct. Dental procedures can generate debris and fluid that threaten the airway.",
            ),
            q(
                "Which factor may increase anaesthetic planning needs during dental surgery?",
                ["Expected oral pain and procedure duration", "Tooth colour alone", "Breed nickname only", "Whether the patient arrived early"],
                0,
                "Correct. Pain level and likely duration are important anaesthetic considerations.",
            ),
        ]

    if "antibiotics in dental surgery" in lower:
        return [
            q(
                "What is the main indication for antibiotics in dental surgery?",
                ["Specific evidence or strong suspicion of bacterial infection where they are likely to help", "All routine scale and polish procedures", "Any extraction regardless of contamination risk", "To replace oral hygiene and debridement"],
                0,
                "Correct. Antibiotics should be used judiciously where there is a clinical indication.",
            ),
            q(
                "Why should antibiotic use in dental cases be selective rather than routine?",
                ["Unnecessary use contributes to resistance and may add little benefit", "Antibiotics eliminate the need for surgery", "Routine use improves enamel strength", "Resistance is irrelevant in veterinary dentistry"],
                0,
                "Correct. Judicious use matters because antibiotics are not needed for every case.",
            ),
        ]

    if "analgesia in dental surgery" in lower:
        return [
            q(
                "Why is analgesia important in dental surgery?",
                ["Dental procedures can be significantly painful", "It only improves cosmetic outcomes", "It is unnecessary if the procedure is short", "Analgesia prevents the need for anaesthesia"],
                0,
                "Correct. Dental disease and treatment can cause substantial pain.",
            ),
            q(
                "What is an advantage of combining local blocks with systemic analgesia in dental procedures?",
                ["Multimodal analgesia can improve pain control and reduce anaesthetic requirement", "It guarantees a shorter extraction in every case", "It removes the need for patient monitoring", "It has no effect on pain pathways"],
                0,
                "Correct. Multimodal analgesia improves control of perioperative pain.",
            ),
        ]

    if "indications for extraction of a tooth" in lower or "difference between closed and surgical extractions" in lower:
        return [
            q(
                "Which is a common indication for tooth extraction?",
                ["Irreversible disease causing pain or loss of function", "Normal healthy enamel", "Mild plaque with no disease", "A normal deciduous tooth at the correct exfoliation stage"],
                0,
                "Correct. Extraction is indicated when tooth disease is irreversible and clinically significant.",
            ),
            q(
                "When is a surgical extraction more likely to be needed than a closed extraction?",
                ["When tooth anatomy or disease makes simple elevation and removal difficult", "When the tooth is already absent", "Only in patients under one year", "Only for incisors in rabbits"],
                0,
                "Correct. Surgical extraction is used when closed extraction is unlikely to be sufficient or safe.",
            ),
        ]

    if "equine clinical examination" in title_lower and ("auscultate" in lower or "3rd eyelid" in lower):
        return [
            q(
                "Which finding is commonly assessed by examining the conjunctiva and third eyelid in the horse?",
                ["Mucous membrane colour and evidence of inflammation", "The exact ovarian cycle stage", "Palmar digital nerve function", "Pulmonary compliance"],
                0,
                "Correct. Ocular and conjunctival examination can inform mucous membrane assessment and local disease.",
            ),
            q(
                "Why is auscultation of the equine heart, lungs, and gut useful during routine examination?",
                ["It helps build familiarity with the range of normal sounds and identify abnormalities", "It is only useful during anaesthesia", "It replaces observation of demeanour", "It sits outside clinical examination"],
                0,
                "Correct. Knowing normal auscultation findings is essential for recognising disease.",
            ),
        ]

    if lower == "describe and explain the main causes and mechanisms of hyperadrenocorticism and hypoadrenocorticism.":
        return [
            q(
                "Which endocrine disorder is caused by chronic excess cortisol production?",
                ["Hyperadrenocorticism", "Hypoadrenocorticism", "Diabetes insipidus", "Hyperparathyroidism"],
                0,
                "Correct. Hyperadrenocorticism refers to excessive glucocorticoid activity.",
            ),
            q(
                "Which mechanism best explains primary hypoadrenocorticism in dogs?",
                ["Destruction of the adrenal cortex causing glucocorticoid and mineralocorticoid deficiency", "Pituitary overproduction of ACTH causing cortisol excess", "Beta-cell destruction causing insulin deficiency", "Excess thyroid hormone release from a functional adenoma"],
                0,
                "Correct. Primary hypoadrenocorticism usually reflects adrenal cortical failure.",
            ),
        ]

    if lower == "explain the similarities and differences in hyperadrenocorticism caused by tumours arising in the pituitary versus the adrenal gland(s).":
        return [
            q(
                "Which form of hyperadrenocorticism is usually associated with bilateral adrenal enlargement?",
                ["Pituitary-dependent hyperadrenocorticism", "Adrenal-dependent hyperadrenocorticism from a unilateral cortisol-secreting tumour", "Iatrogenic hyperadrenocorticism", "Hypoadrenocorticism"],
                0,
                "Correct. Chronic ACTH stimulation in pituitary-dependent disease commonly enlarges both adrenal glands.",
            ),
            q(
                "Which feature best supports an adrenal tumour rather than a pituitary cause of hyperadrenocorticism?",
                ["One enlarged adrenal gland with the opposite gland reduced in size", "Bilateral adrenal hyperplasia", "Low circulating cortisol concentration", "Marked azotaemia as the defining lesion"],
                0,
                "Correct. A functional unilateral adrenal tumour often suppresses the contralateral gland.",
            ),
        ]

    if lower == "describe and explain the main causes and mechanisms of diabetes mellitus.":
        return [
            q(
                "What is the central metabolic problem in diabetes mellitus?",
                ["Persistent hyperglycaemia due to inadequate insulin effect", "Excess aldosterone secretion causing sodium retention", "Failure of ADH release causing hyposthenuria", "Overproduction of cortisol by the adrenal medulla"],
                0,
                "Correct. Diabetes mellitus reflects deficient insulin secretion, insulin resistance, or both.",
            ),
            q(
                "Which process contributes directly to diabetic ketoacidosis?",
                ["Increased fat breakdown with ketone production", "Suppression of gluconeogenesis", "Increased insulin-mediated glucose uptake", "Reduced hepatic fatty acid oxidation"],
                0,
                "Correct. Insulin deficiency promotes lipolysis and ketogenesis.",
            ),
        ]

    if lower == "briefly explain the principle pathological features of insulin secreting beta-cell tumours.":
        return [
            q(
                "What biochemical abnormality is classically associated with an insulin-secreting beta-cell tumour?",
                ["Hypoglycaemia with inappropriately persistent insulin secretion", "Hyperglycaemia with absent insulin", "Hypercalcaemia with low phosphate", "Marked hypernatraemia with low potassium"],
                0,
                "Correct. Insulinomas cause excessive insulin release despite low blood glucose.",
            ),
            q(
                "Why do insulinomas commonly cause episodic weakness or collapse?",
                ["Neuroglycopenia caused by recurrent hypoglycaemia", "Acute hypercapnia from alveolar hypoventilation", "Loss of mineralocorticoids causing severe hypernatraemia", "Pulmonary thromboembolism in every case"],
                0,
                "Correct. The brain is highly dependent on glucose, so hypoglycaemia causes neurological signs.",
            ),
        ]

    if lower == "describe the clinical signs and common laboratory abnormalities associated with hypoadrenocorticism (addison's) in dogs":
        return [
            q(
                "Which electrolyte pattern is classically associated with typical canine hypoadrenocorticism?",
                ["Hyponatraemia with hyperkalaemia", "Hypernatraemia with hypokalaemia", "Hypercalcaemia with hypophosphataemia", "Hypochloraemia with severe hyperglycaemia"],
                0,
                "Correct. Loss of mineralocorticoid activity produces sodium loss and potassium retention.",
            ),
            q(
                "Which presentation is most consistent with Addison's disease in a dog?",
                ["Intermittent vomiting, diarrhoea, lethargy, and collapse", "Polyphagia with marked weight gain and pendulous abdomen only", "Acute haemorrhagic diarrhoea after a dietary indiscretion only", "Persistent cough with inspiratory stridor only"],
                0,
                "Correct. Hypoadrenocorticism often causes vague gastrointestinal signs and episodic collapse.",
            ),
        ]

    if lower == "describe the tests used for diagnosis of hypoadrenocorticism in dogs":
        return [
            q(
                "Which test is used to confirm hypoadrenocorticism in dogs?",
                ["ACTH stimulation test", "Low-dose dexamethasone suppression test", "Bile acid stimulation test", "Buccal mucosal bleeding time"],
                0,
                "Correct. The ACTH stimulation test is the standard confirmatory test for Addison's disease.",
            ),
            q(
                "What ACTH stimulation test result supports hypoadrenocorticism?",
                ["Little or no increase in cortisol after ACTH administration", "Marked cortisol suppression after dexamethasone", "High resting T4 concentration", "Severe post-prandial hypertriglyceridaemia"],
                0,
                "Correct. Adrenal glands affected by Addison's disease fail to mount an appropriate cortisol response.",
            ),
        ]

    if lower == "explain the difference between typical and atypical hypoadrenocorticism":
        return [
            q(
                "What most clearly distinguishes atypical from typical hypoadrenocorticism?",
                ["Atypical cases may lack the classic sodium and potassium abnormalities", "Atypical cases always have severe hyperkalaemia", "Typical cases never have glucocorticoid deficiency", "Atypical cases only occur in cats"],
                0,
                "Correct. Atypical Addison's often presents with glucocorticoid deficiency without obvious mineralocorticoid-related electrolyte changes.",
            ),
            q(
                "Which form of Addison's is more likely to show the classic Na:K changes at presentation?",
                ["Typical hypoadrenocorticism", "Atypical hypoadrenocorticism", "Iatrogenic Cushing's syndrome", "Pituitary-dependent hyperadrenocorticism"],
                0,
                "Correct. Typical Addison's involves clinically important mineralocorticoid deficiency.",
            ),
        ]

    if lower == "discuss the management of hypoadrenocorticism in dogs, including the approach to an addisonian crisis":
        return [
            q(
                "What is the priority in managing an Addisonian crisis?",
                ["Rapid intravenous fluid therapy and glucocorticoid support", "Immediate insulin therapy to reduce glucose", "Thoracocentesis before any blood pressure support", "Long-term dietary phosphate restriction only"],
                0,
                "Correct. Shock and electrolyte disturbances require urgent stabilisation with fluids and steroids.",
            ),
            q(
                "Which treatment is commonly used for long-term mineralocorticoid replacement in dogs with typical Addison's disease?",
                ["DOCP", "Methimazole", "Furosemide", "Phenobarbital"],
                0,
                "Correct. Desoxycorticosterone pivalate is commonly used for long-term mineralocorticoid supplementation.",
            ),
        ]

    if lower == "describe how to perform a pre-anaesthetic assessment":
        return [
            q(
                "Which element is a core part of a pre-anaesthetic assessment?",
                ["History, physical examination, and review of relevant test results", "Choosing the surgical suture pattern first", "Performing thoracotomy before auscultation", "Skipping cardiovascular assessment in all young animals"],
                0,
                "Correct. Pre-anaesthetic assessment combines history, examination, and targeted diagnostics.",
            ),
            q(
                "Why is auscultation important before anaesthesia?",
                ["It may identify previously unrecognised cardiac or respiratory disease that affects risk", "It determines the sterilisation method for instruments", "It replaces the need for body weight measurement", "It is only relevant during recovery"],
                0,
                "Correct. Cardiopulmonary abnormalities influence anaesthetic planning and monitoring.",
            ),
        ]

    if lower == "recognise the importance of safety checklists in improving patient safety.":
        return [
            q(
                "What is the main purpose of an anaesthetic safety checklist?",
                ["To reduce omissions and communication errors before critical steps", "To replace all patient monitoring during anaesthesia", "To determine the patient's blood type", "To estimate the cost of the procedure"],
                0,
                "Correct. Checklists improve consistency and reduce preventable human error.",
            ),
            q(
                "Which item belongs on a pre-anaesthetic safety checklist?",
                ["Confirmation of patient identity, procedure, and equipment readiness", "Selection of histopathology stains for biopsy processing", "Calculation of expected milk yield", "Assignment of a fracture classification"],
                0,
                "Correct. Identity, procedure, drugs, airway, and equipment checks are central checklist items.",
            ),
        ]

    if lower == "outline when ancillary diagnostic tests may be appropriate before anaesthesia":
        return [
            q(
                "When are ancillary tests before anaesthesia most justified?",
                ["When signalment, history, or examination suggests disease that may alter anaesthetic risk", "For every patient regardless of age or procedure with no exceptions", "Only after induction of anaesthesia", "Only for orthopaedic cases"],
                0,
                "Correct. Testing should be targeted to the individual patient's risk profile and planned procedure.",
            ),
            q(
                "Which patient is most likely to benefit from pre-anaesthetic blood testing?",
                ["An older dog with weight loss and a newly detected heart murmur", "A healthy young patient for a very minor procedure with no abnormalities", "A toy model used for clinical skills practice", "A cadaver used for anatomy teaching"],
                0,
                "Correct. Targeted testing is most useful when there are clinical concerns or higher-risk features.",
            ),
        ]

    if lower == "describe the duties of the employer and employee with respect to health and safety":
        return [
            q(
                "Which statement best reflects employer duties under health and safety law?",
                ["Provide a safe working environment, training, and suitable risk control measures", "Delegate all legal responsibility to employees", "Avoid documenting hazards to reduce paperwork", "Focus only on client safety and not staff safety"],
                0,
                "Correct. Employers must assess risks and put appropriate controls, information, and training in place.",
            ),
            q(
                "What is an employee's responsibility in relation to workplace health and safety?",
                ["Follow training and procedures and use equipment safely", "Ignore unsafe practices if a senior person is present", "Perform tasks outside competence without supervision", "Leave all incident reporting to the practice owner"],
                0,
                "Correct. Employees must cooperate with safety systems and act responsibly.",
            ),
        ]

    if lower.startswith("recognise the hazards associated with the items below and describe what measures should be taken to minimise the risk of these hazards occurring or causing harm"):
        return [
            q(
                "Which measure reduces exposure to waste anaesthetic gases in veterinary practice?",
                ["Use effective scavenging and check equipment for leaks", "Increase fresh gas flow into the room", "Remove all ventilation from the theatre", "Avoid cuff inflation of endotracheal tubes"],
                0,
                "Correct. Scavenging and leak prevention reduce staff exposure to anaesthetic gases.",
            ),
            q(
                "What is an important control measure for ionising radiation hazards?",
                ["Minimise exposure time, maximise distance, and use shielding", "Stand as close as possible to the beam source", "Hold patients manually whenever possible", "Use repeated exposures instead of proper positioning"],
                0,
                "Correct. Time, distance, and shielding are the core principles of radiation safety.",
            ),
        ]

    if lower == "discuss who is responsible for injuries sustained by people due to animals in the veterinary clinic":
        return [
            q(
                "When an injury occurs in a veterinary clinic, what determines who may bear responsibility?",
                ["The circumstances, duty of care, and whether reasonable precautions were taken", "Only the species involved", "Only whether the animal had previous vaccinations", "Only the cost of treatment after the injury"],
                0,
                "Correct. Responsibility depends on risk management, supervision, and the facts of the incident.",
            ),
            q(
                "Which action best helps reduce liability for animal-related injury in clinic?",
                ["Use documented risk assessment, appropriate restraint, and trained handlers", "Allow any available person to restrain fractious animals", "Avoid recording near-miss events", "Assume owners are always solely responsible once inside the building"],
                0,
                "Correct. Training, restraint planning, and documentation help reduce avoidable harm and support safe practice.",
            ),
        ]

    if lower == "define the term osteoarthritis and summarise the pathophysiology underlying the development of the condition":
        return [
            q(
                "Which description best defines osteoarthritis?",
                ["A chronic joint disease involving cartilage degeneration, synovitis, and periarticular bone change", "An acute bacterial osteomyelitis affecting only the cortex", "A congenital failure of tendon formation", "A disorder caused solely by systemic hypertension"],
                0,
                "Correct. Osteoarthritis is a degenerative, whole-joint disease rather than a simple cartilage-only lesion.",
            ),
            q(
                "Which change is commonly involved in osteoarthritis pathogenesis?",
                ["Progressive loss of articular cartilage with secondary osteophyte formation", "Diffuse replacement of synovium by skeletal muscle", "Primary loss of all mineralised bone from the entire skeleton", "Acute thrombosis of the aorta as the defining lesion"],
                0,
                "Correct. Cartilage damage, inflammation, and periarticular bone remodelling are key features of OA.",
            ),
        ]

    if lower == "discuss the impact of chronic pain on animal welfare and quality of life":
        return [
            q(
                "Which change commonly suggests chronic pain is reducing a dog's quality of life?",
                ["Reduced willingness to exercise, play, or interact normally", "Improved appetite with increased activity", "Markedly improved gait after rest only", "Development of a new heart murmur only"],
                0,
                "Correct. Behavioural change and reduced normal activity are common indicators of chronic pain burden.",
            ),
            q(
                "Why is chronic pain considered a welfare issue?",
                ["It can impair behaviour, mobility, rest, and normal engagement with the environment", "It only affects radiographic appearance", "It has no effect unless lameness is severe", "It matters only when surgery is planned"],
                0,
                "Correct. Welfare assessment must include how persistent pain affects normal life and behaviour.",
            ),
        ]

    if lower == "identify tools suitable for owners and vets to use to assess quality of life in dogs and cats":
        return [
            q(
                "Which approach is most appropriate for assessing quality of life in a chronic pain patient?",
                ["Use validated owner questionnaires alongside clinical reassessment", "Rely only on a single radiograph", "Assess quality of life only at the first visit", "Use body temperature as the sole measure"],
                0,
                "Correct. Quality-of-life assessment combines owner observations with veterinary evaluation.",
            ),
            q(
                "Why are owner-completed quality-of-life tools useful?",
                ["They capture day-to-day function and behaviour outside the clinic", "They replace the need for any clinical examination", "They diagnose the exact pathology without other tests", "They are only valid for equine patients"],
                0,
                "Correct. Owners observe mobility, appetite, rest, and behaviour in the home environment.",
            ),
        ]

    if lower == "explain how to assess a wound":
        return [
            q(
                "Which factor is important when assessing a wound initially?",
                ["Its location, depth, contamination, and tissue viability", "The owner's preferred suture colour", "Only the age of the patient", "Whether the patient has been microchipped"],
                0,
                "Correct. Wound assessment considers extent, contamination, blood supply, and tissue health.",
            ),
            q(
                "Which finding would make a wound less suitable for immediate primary closure?",
                ["Heavy contamination with devitalised tissue present", "Clean sharply incised edges seen immediately after injury", "Minimal dead space and good blood supply", "A short duration since injury with healthy tissue"],
                0,
                "Correct. Contamination and devitalised tissue increase infection risk and often require further management first.",
            ),
        ]

    if lower == "explain the principles of cleaning, debridement, closure and the management of excess granulation tissue":
        return [
            q(
                "What is the main aim of wound debridement?",
                ["Remove devitalised or contaminated tissue to support healthy healing", "Increase bacterial burden to stimulate inflammation", "Prevent all wound drainage", "Replace the need for lavage"],
                0,
                "Correct. Debridement helps convert the wound into a healthier bed for healing.",
            ),
            q(
                "How is exuberant granulation tissue usually managed in a wound?",
                ["Trim excessive tissue and correct the cause of ongoing irritation or motion", "Apply more contamination to stimulate contraction", "Always close the wound immediately regardless of contamination", "Ignore it because it always resolves without consequence"],
                0,
                "Correct. Excess granulation tissue often needs controlled reduction and improved wound management.",
            ),
        ]

    if lower == "describe the use of medications, dressings and bandages":
        return [
            q(
                "Which dressing type is often chosen when a wound is heavily exuding?",
                ["An absorbent dressing", "A rigid cast as the first-line dressing", "A completely occlusive dressing with no monitoring", "A dry uncovered wound bed in all cases"],
                0,
                "Correct. Dressing choice should match the wound's exudate and healing stage.",
            ),
            q(
                "What is an important function of a properly applied bandage?",
                ["Protect the wound and manage contamination, exudate, or swelling", "Replace the need for wound assessment", "Guarantee healing without further care", "Sterilise infected tissue by compression alone"],
                0,
                "Correct. Bandages protect tissue and help control the wound environment.",
            ),
        ]

    if lower == "apply knowledge of the structure and function of the nervous system to the neurological examination and use this to explain normal findings and selected abnormal findings":
        return [
            q(
                "Why must neuroanatomy be linked to the neurological examination?",
                ["Because abnormal findings can only be interpreted by knowing which pathways or regions are being tested", "Because lesion localisation depends only on radiography", "Because neurological examination is separate from nervous system function", "Because all abnormal findings indicate the same lesion site"],
                0,
                "Correct. Examination findings are meaningful only when tied to the structures and pathways being assessed.",
            ),
            q(
                "What does a postural reaction deficit without obvious weakness most directly suggest?",
                ["Abnormal proprioceptive pathway function", "Primary liver failure", "A cranial abdominal wound", "Exclusive disease of the urinary bladder"],
                0,
                "Correct. Postural reaction deficits commonly indicate dysfunction affecting proprioceptive pathways.",
            ),
        ]

    if lower == "outline the principles of lesion localisation":
        return [
            q(
                "What is the purpose of lesion localisation in a neurological case?",
                ["To identify the most likely neuroanatomical site of dysfunction", "To determine the exact histopathological diagnosis immediately", "To replace the need for a history", "To decide only which antibiotic to use"],
                0,
                "Correct. Lesion localisation narrows differentials by identifying the affected neuroanatomical region.",
            ),
            q(
                "Which combination of findings most strongly supports a forebrain lesion?",
                ["Seizures with contralateral postural reaction deficits", "LMN paresis affecting both pelvic limbs only", "Vestibular ataxia with pathological nystagmus only", "Loss of panniculus with normal mental status only"],
                0,
                "Correct. Seizures and contralateral deficits commonly indicate forebrain involvement.",
            ),
        ]

    if lower == "explain the physiological and anatomical basis for the responses tested during the neurological examination.":
        return [
            q(
                "What must be intact for a spinal reflex to be present?",
                ["A complete reflex arc including sensory nerve, spinal segment, motor nerve, and effector muscle", "Only the cerebral cortex", "Only the cerebellum", "Only the contralateral limb muscles"],
                0,
                "Correct. Reflexes depend on an intact reflex arc.",
            ),
            q(
                "Why does a menace response test more than vision alone?",
                ["It requires intact visual pathways, cerebellar modulation, and facial motor function", "It only tests retinal blood supply", "It measures auditory acuity rather than vision", "It is a pure spinal reflex"],
                0,
                "Correct. Menace is a learned response involving multiple anatomical components.",
            ),
        ]

    if lower == "describe \"normal\" equine parameter ranges for temperature, pulse and respiration":
        return [
            q(
                "Which set of values is closest to normal adult equine TPR ranges at rest?",
                ["Temperature about 37.2-38.3 C, pulse about 28-44 bpm, respiration about 8-16 breaths/min", "Temperature 35 C, pulse 12 bpm, respiration 2 breaths/min", "Temperature 40.5 C, pulse 90 bpm, respiration 40 breaths/min", "Temperature 39.5 C, pulse 65 bpm, respiration 1 breath/min"],
                0,
                "Correct. Those ranges are broadly consistent with normal resting adult equine parameters.",
            ),
            q(
                "Which finding would be abnormal enough to warrant closer assessment in an otherwise resting adult horse?",
                ["Heart rate of 60 beats per minute", "Respiratory rate of 12 breaths per minute", "Temperature of 38.0 C", "Pink moist mucous membranes"],
                0,
                "Correct. A resting adult horse with a heart rate around 60 bpm is tachycardic and warrants investigation.",
            ),
        ]

    if lower == "identify where and how to safely perform a clinical examination in a healthy horse including :":
        return [
            q(
                "What is the safest general approach when beginning a routine clinical examination of a healthy horse?",
                ["Examine the horse in a controlled environment with an experienced handler and clear escape routes", "Stand directly behind the horse without warning it", "Approach quickly from the blind spot", "Perform restraint before any visual assessment"],
                0,
                "Correct. Safe equine examination depends on environment, handler support, and controlled approach.",
            ),
            q(
                "Why is observation from a distance useful before hands-on examination?",
                ["It allows assessment of demeanour, posture, respiratory effort, and obvious asymmetry before close contact", "It replaces palpation and auscultation completely", "It is only useful in colic surgery", "It prevents any need for a handler"],
                0,
                "Correct. Initial visual inspection gives important information while preserving safety.",
            ),
        ]

    if lower == "palpate digital, facial, transverse facial arteries in the horse":
        return [
            q(
                "Which artery is commonly palpated at the ventral border of the mandible in the horse?",
                ["Facial artery", "Median artery", "Internal carotid artery", "Dorsal metatarsal artery"],
                0,
                "Correct. The facial artery is commonly palpated where it crosses the mandible.",
            ),
            q(
                "Why are digital arteries palpated during equine examination?",
                ["To assess pulse quality and possible increased digital perfusion associated with foot pain", "To determine gastrointestinal motility", "To estimate liver enzyme activity", "To stage dental eruption"],
                0,
                "Correct. Bounding digital pulses may support suspicion of painful foot pathology such as laminitis.",
            ),
        ]

    if lower == "explain how the descriptive process forms part of the overall diagnostic process":
        return [
            q(
                "What is the main purpose of descriptive pathology before reaching an interpretation?",
                ["To record objective lesions accurately before assigning cause or significance", "To choose treatment before examining tissues", "To replace clinical history completely", "To classify every lesion as neoplastic"],
                0,
                "Correct. Objective lesion description is the foundation for interpretation and diagnosis.",
            ),
            q(
                "Why is an objective gross description useful in the diagnostic process?",
                ["It provides reproducible lesion information that supports a later morphologic diagnosis", "It makes ancillary testing unnecessary", "It proves the aetiology without other evidence", "It only matters for legal cases"],
                0,
                "Correct. Careful description supports consistent communication and diagnostic reasoning.",
            ),
        ]

    if lower == "explain and apply the basic principles and terminology used to objectively describe gross pathological changes in tissues/organs":
        return [
            q(
                "Which feature belongs in an objective gross lesion description?",
                ["Location, size, colour, shape, and distribution", "The presumed bacterial species without evidence", "The treatment plan only", "The owner's preferred terminology"],
                0,
                "Correct. Objective description uses observable lesion characteristics.",
            ),
            q(
                "Which term best describes multiple separate lesions scattered through an organ?",
                ["Multifocal", "Diffuse", "Unilateral", "Pedunculated"],
                0,
                "Correct. Multifocal describes multiple distinct lesions separated by normal tissue.",
            ),
        ]

    if lower == "explain and apply the principles in creating a morphologic diagnosis":
        return [
            q(
                "Which sequence best reflects a morphologic diagnosis?",
                ["Severity, duration, distribution, and lesion type in the affected organ", "Treatment, prognosis, and billing code", "Signalment, diet, and owner complaint only", "Aetiology first with no lesion description"],
                0,
                "Correct. A morphologic diagnosis summarises the lesion in a structured descriptive form.",
            ),
            q(
                "Which phrase is the best example of a morphologic diagnosis?",
                ["Severe diffuse chronic suppurative bronchopneumonia", "Probably bacterial disease", "Likely caused by poor management", "Abnormal lung"],
                0,
                "Correct. A good morphologic diagnosis states lesion type and descriptive qualifiers objectively.",
            ),
        ]

    if lower == "discuss diagnostic approaches to solid and non-solid neoplasia in small and large animals":
        return [
            q(
                "Which diagnostic method is commonly used to obtain a tissue diagnosis for a solid tumour?",
                ["Biopsy with histopathology", "Faecal flotation", "ACTH stimulation testing", "Urine specific gravity alone"],
                0,
                "Correct. Histopathology is commonly used to diagnose and classify solid masses.",
            ),
            q(
                "Which sample type is especially important when investigating non-solid neoplasia such as lymphoma or leukaemia?",
                ["Blood, marrow, or lymphoid tissue samples for cytology or flow-based assessment", "Hoof horn scrapings only", "Bronchoalveolar lavage only for every case", "Milk bacteriology only"],
                0,
                "Correct. Haematopoietic and lymphoid neoplasms often require blood, marrow, or lymphoid sampling.",
            ),
        ]

    if lower == "summarise the clinical staging of cancers":
        return [
            q(
                "What is the main purpose of clinical staging in oncology?",
                ["To determine the extent of disease within the patient", "To grade tumour cells microscopically", "To identify the precise molecular mutation in every case", "To predict anaesthetic depth"],
                0,
                "Correct. Staging assesses how far the disease has spread in the body.",
            ),
            q(
                "Which assessment is commonly part of cancer staging?",
                ["Evaluation for local invasion and distant metastasis", "Routine hoof trimming", "Measurement of tear production only", "Determination of coat colour"],
                0,
                "Correct. Staging typically includes assessment of local, nodal, and distant spread.",
            ),
        ]

    if lower == "outline reasons for referral of small animals and horses with tumours":
        return [
            q(
                "Which situation is a strong reason to refer a tumour case?",
                ["The patient may benefit from advanced imaging, specialist surgery, or radiotherapy", "The mass is already fully characterised and cured without treatment", "Referral is only for cosmetic reasons", "The owner wants vaccination advice only"],
                0,
                "Correct. Referral is appropriate when advanced diagnostics or treatment options may improve care.",
            ),
            q(
                "Why might referral be appropriate before attempting excision of a challenging tumour?",
                ["Poor first surgery can compromise future local control and treatment options", "Referral always delays diagnosis with no benefit", "Biopsy is never useful before surgery", "Margins do not matter in oncology"],
                0,
                "Correct. Planning first treatment well is important because incomplete or poorly placed surgery can worsen outcomes.",
            ),
        ]

    if lower == "briefly describe bacterial protein synthesis and the points of drug intervention by the major classes of antibacterial drugs":
        return [
            q(
                "Which bacterial structure is targeted by many protein-synthesis-inhibiting antibacterials?",
                ["The 30S or 50S ribosomal subunit", "The lysosomal membrane", "The mitotic spindle", "The cell nucleus"],
                0,
                "Correct. Many antibacterial classes inhibit bacterial ribosomes.",
            ),
            q(
                "Which class acts at the 30S ribosomal subunit?",
                ["Aminoglycosides", "Macrolides", "Lincosamides", "Chloramphenicol"],
                0,
                "Correct. Aminoglycosides target the 30S ribosomal subunit.",
            ),
        ]

    if lower == "explain how drugs are selective for inhibiting bacterial over mammalian protein synthesis":
        return [
            q(
                "Why can many antibacterials selectively inhibit bacterial protein synthesis?",
                ["Bacterial ribosomes differ structurally from mammalian cytoplasmic ribosomes", "Bacteria do not synthesise proteins", "Mammalian cells lack ribosomes entirely", "Bacterial proteins are made only in the nucleus"],
                0,
                "Correct. Selectivity depends largely on differences between bacterial and mammalian ribosomes.",
            ),
            q(
                "Why can mitochondrial toxicity still occur with some protein-synthesis inhibitors?",
                ["Mitochondria retain bacterial-like ribosomal features", "Mitochondria are cell-wall deficient bacteria in the bloodstream", "Mitochondria contain only DNA and no ribosomes", "Mitochondria are unaffected by all drugs"],
                0,
                "Correct. Mitochondrial similarity to bacteria helps explain some adverse effects.",
            ),
        ]

    if lower == "summarise the uses and side effects of antibacterial drugs targeting protein synthesis":
        return [
            q(
                "Which adverse effect is classically associated with aminoglycosides?",
                ["Nephrotoxicity", "Severe haemolysis in all species", "Marked hypoglycaemia", "Corneal ulceration as the main toxicity"],
                0,
                "Correct. Aminoglycosides are well known for nephrotoxicity and ototoxicity risks.",
            ),
            q(
                "Which class is commonly used against respiratory pathogens and concentrates well intracellularly?",
                ["Macrolides", "Beta-lactams", "Sulfonylureas", "NSAIDs"],
                0,
                "Correct. Macrolides are often useful for susceptible respiratory pathogens and intracellular organisms.",
            ),
        ]

    if lower == "discuss the common causes of lameness in sheep":
        return [
            q(
                "Which condition is a common infectious cause of lameness in sheep?",
                ["Footrot", "Mitral valve dysplasia", "Equine laminitis", "Canine cruciate rupture"],
                0,
                "Correct. Footrot is a common and important cause of lameness in sheep.",
            ),
            q(
                "Which non-infectious problem can also cause lameness in sheep?",
                ["White line disease", "Hyperthyroidism", "Pancreatitis", "Cataract"],
                0,
                "Correct. Lameness differentials include both infectious and non-infectious foot lesions.",
            ),
        ]

    if lower == "discuss the clinicals signs, diagnosis, treatment and prevention of contagious ovine digital dermatitis (codd) and footrot in sheep; plan an approach to managing an outbreak of infectious lameness in a flock of sheep":
        return [
            q(
                "What is a key management principle during an outbreak of infectious lameness in sheep?",
                ["Rapid identification and treatment of affected sheep with measures to reduce transmission", "Delay all action until the end of the grazing season", "Cull the whole flock immediately without diagnosis", "Trim every foot aggressively regardless of lesion type"],
                0,
                "Correct. Early case management and flock-level control are central to outbreak control.",
            ),
            q(
                "Which feature is especially associated with CODD rather than classic footrot?",
                ["Separation and avulsion of the hoof horn beginning at the coronary band", "Primary lungworm-associated coughing", "Swelling of the parotid gland", "Generalised lymphadenopathy"],
                0,
                "Correct. CODD often begins at the coronary band and can cause horn capsule detachment.",
            ),
        ]

    if lower == "discuss how to manage pain in sheep":
        return [
            q(
                "Which approach best reflects good pain management in sheep with lameness?",
                ["Use appropriate analgesia alongside treatment of the underlying cause", "Avoid analgesia because it masks disease", "Treat only if the sheep becomes recumbent", "Delay analgesia until after slaughterhouse inspection"],
                0,
                "Correct. Pain relief should be integrated with disease-specific treatment.",
            ),
            q(
                "Why is pain management important in lame sheep?",
                ["Pain reduces welfare and may impair feeding, movement, and recovery", "Pain has no production impact", "Analgesia is only needed in companion animals", "Pain is irrelevant if lameness is infectious"],
                0,
                "Correct. Welfare and function are both affected by untreated pain.",
            ),
        ]

    if lower == "discuss the implications of drug resistance for the control of parasitic infections and the management of clinical disease in veterinary animals.":
        return [
            q(
                "What is a major consequence of anthelmintic resistance?",
                ["Reduced efficacy of standard treatments against target parasites", "Guaranteed elimination of all pasture contamination", "Improved efficacy of every drug class", "Loss of all ectoparasites after one treatment"],
                0,
                "Correct. Resistance means formerly reliable drugs may no longer control infection effectively.",
            ),
            q(
                "Why is drug resistance a welfare concern in parasitology?",
                ["Treatment failure can allow persistent disease, production loss, and suffering", "Resistance only affects laboratory testing", "It matters only in wildlife populations", "It has no effect once diagnosis is made"],
                0,
                "Correct. Poor parasite control can worsen clinical disease and welfare.",
            ),
        ]

    if lower == "identify and evaluate key examples of drug resistance challenges in major veterinary parasite-host systems (e.g., equine, bovine, small ruminants, companion animals).":
        return [
            q(
                "In which host-parasite system is anthelmintic resistance especially well recognised?",
                ["Gastrointestinal nematodes of small ruminants", "Bacterial mastitis in dairy cattle", "Canine cruciate disease", "Equine recurrent uveitis"],
                0,
                "Correct. Resistance in small-ruminant gastrointestinal nematodes is a major veterinary problem.",
            ),
            q(
                "Why is knowledge of host-parasite-specific resistance patterns important?",
                ["Resistance risks and affected drug classes differ between systems", "Every parasite in every host has the same resistance profile", "It only affects diagnostic imaging choices", "Resistance can be predicted from breed alone"],
                0,
                "Correct. Control decisions must reflect the host, parasite, and local resistance situation.",
            ),
        ]

    if lower == "apply core concepts to propose integrated parasite control programs that balance efficacy, sustainability, and animal welfare.":
        return [
            q(
                "Which strategy is most consistent with integrated parasite control?",
                ["Combine targeted treatment with diagnostics, grazing or hygiene measures, and monitoring", "Treat every animal at fixed intervals indefinitely with one drug", "Avoid diagnostics because treatment history is enough", "Base treatment only on owner preference"],
                0,
                "Correct. Integrated control uses multiple measures to reduce selection pressure and maintain welfare.",
            ),
            q(
                "Why is reducing unnecessary treatment important in sustainable parasite control?",
                ["It helps slow selection for resistance while maintaining effective control", "It guarantees parasite eradication from the environment immediately", "It makes diagnostics obsolete", "It removes the need to consider welfare"],
                0,
                "Correct. Avoiding unnecessary dosing is a key part of resistance management.",
            ),
        ]

    if lower == "create a logical differential list for the main causes of sudden death in cattle and sheep":
        return [
            q(
                "Which feature makes a differential list for sudden death more useful?",
                ["Prioritising causes by signalment, history, and lesion pattern", "Listing diseases alphabetically without context", "Including only one diagnosis to save time", "Ignoring toxic and infectious causes"],
                0,
                "Correct. Differential lists should be structured around the case evidence.",
            ),
            q(
                "Which category should be considered in sudden death of grazing ruminants?",
                ["Toxic, infectious, metabolic, and traumatic causes", "Only congenital heart disease", "Only behavioural disorders", "Only orthopaedic injury"],
                0,
                "Correct. Sudden death in livestock has a broad differential that includes several major categories.",
            ),
        ]

    if lower == "describe the key common features of clostridial disease in cattle and sheep":
        return [
            q(
                "What is a common feature of many clostridial diseases in ruminants?",
                ["Rapid onset with toxin-mediated severe disease and sudden death", "Chronic slowly progressive nasal discharge only", "Primary viral immunosuppression as the defining lesion", "Exclusive transmission by ticks"],
                0,
                "Correct. Clostridial diseases often progress rapidly because of potent toxin production.",
            ),
            q(
                "Why is vaccination important in clostridial disease control?",
                ["Because treatment is often unrewarding once toxin-mediated disease is established", "Because antibiotics alone reliably prevent all cases", "Because clostridial spores cannot persist in the environment", "Because affected animals always recover without intervention"],
                0,
                "Correct. Prevention is central because disease can be peracute and fatal.",
            ),
        ]

    if lower == "describe the clinical signs, diagnosis, treatment and prevention of the common and/or important clostridial diseases in cattle and sheep (in particular clostridial myositis, pulpy kidney, black disease, tetanus and botulism)":
        return [
            q(
                "Which disease is classically associated with rigid muscle stiffness and prolapse of the third eyelid?",
                ["Tetanus", "Pulpy kidney", "Black disease", "Clostridial myositis"],
                0,
                "Correct. Tetanus causes muscle rigidity and characteristic facial and ocular signs.",
            ),
            q(
                "What is the most important preventive measure against many clostridial diseases in cattle and sheep?",
                ["Appropriate vaccination programmes", "Routine antifungal treatment", "Thoracic radiography", "Daily insulin injections"],
                0,
                "Correct. Vaccination is central to prevention of major clostridial diseases.",
            ),
        ]

    if lower == "describe the purpose and importance of differential diagnoses in clinical reasoning":
        return [
            q(
                "Why is a differential diagnosis list important in clinical reasoning?",
                ["It structures thinking about plausible causes before tests are chosen", "It guarantees the first listed diagnosis is correct", "It replaces history taking", "It is only needed after treatment fails"],
                0,
                "Correct. Differentials organise reasoning and guide investigation.",
            ),
            q(
                "What is a good differential list meant to reflect?",
                ["The most plausible causes based on the current evidence", "Every disease in the textbook in random order", "Only the clinician's favourite diagnosis", "Only conditions with a surgical treatment"],
                0,
                "Correct. Differential diagnoses should be evidence-based and case-specific.",
            ),
        ]

    if lower == "apply a structured approach to generating a differential diagnoses framework":
        return [
            q(
                "What is the benefit of using a structured framework for differentials?",
                ["It reduces omission of important categories and helps organise reasoning", "It makes physical examination unnecessary", "It ensures rare diseases always rank first", "It avoids the need to revise the list later"],
                0,
                "Correct. Frameworks help clinicians consider relevant categories systematically.",
            ),
            q(
                "Which approach best fits structured differential generation?",
                ["Use problem localisation and disease categories to group likely causes", "Pick a diagnosis before taking a history", "List conditions by alphabetical order only", "Focus only on diseases seen in the last week"],
                0,
                "Correct. Good frameworks use anatomy, physiology, and disease mechanisms to build the list.",
            ),
        ]

    if lower == "demonstrate the ability to revise the differential diagnosis list as new evidence becomes available":
        return [
            q(
                "What should happen to a differential list after new examination or test results are obtained?",
                ["It should be updated so more likely diagnoses move up and unsupported ones drop down", "It should stay unchanged to avoid bias", "It should be discarded after the first visit", "It should only ever increase in length"],
                0,
                "Correct. Differential lists should evolve as new evidence is collected.",
            ),
            q(
                "Which finding would justify reprioritising differentials?",
                ["New evidence that strongly supports or contradicts a candidate diagnosis", "The clinician's mood changing during the consult", "The order in which textbooks list diseases", "The colour of the patient's lead rope"],
                0,
                "Correct. Reprioritisation should be evidence-driven.",
            ),
        ]

    if lower == "identify key parasitic threats in dogs and cats, including gastrointestinal nematodes, lungworm, tapeworms and ectoparasites; analyse parasite life cycles to determine optimal points for intervention, including strategic use of diagnostics and treatments to reduce infection pressure and drug use; evaluate the role of drug resistance in shaping sustainable control strategies for major parasites":
        return [
            q(
                "Why is understanding parasite life cycles useful when designing control plans for dogs and cats?",
                ["It helps time diagnostics and treatment to interrupt transmission effectively", "It only matters for post-mortem diagnosis", "It removes the need to identify the parasite involved", "It is relevant only for farm animals"],
                0,
                "Correct. Life-cycle knowledge informs when and where intervention is most effective.",
            ),
            q(
                "Which factor supports sustainable parasite control in small animals?",
                ["Using targeted treatment based on parasite risk and evidence rather than routine indiscriminate dosing", "Treating all pets every week with multiple products regardless of risk", "Ignoring resistance because companion animal parasites do not develop it", "Avoiding all diagnostic testing"],
                0,
                "Correct. Targeted, evidence-based control reduces unnecessary selection pressure.",
            ),
        ]

    if lower == "identify the potential environmental impact of parasite control in dogs and cats; design integrated parasite control plans for dogs and cats that involve multiple parasite species and consider seasonal epidemiology, pet and owner factors":
        return [
            q(
                "Which factor should be considered when building an integrated parasite plan for a dog or cat?",
                ["Season, lifestyle, travel, contact risk, and owner compliance", "Only the animal's coat colour", "Only whether the practice stocks one product", "Only the current weather on the day of consultation"],
                0,
                "Correct. Effective plans depend on risk factors, seasonality, and practical owner factors.",
            ),
            q(
                "Why is environmental impact relevant when choosing parasite control products?",
                ["Some compounds may affect non-target organisms after environmental release", "Parasite products have no effect outside the patient", "Environmental impact only matters in equine practice", "It is irrelevant if the product is licensed"],
                0,
                "Correct. Sustainable parasite control includes minimising unintended environmental harm.",
            ),
        ]

    if lower == "outline the parasite control requirements of pet travel beyond the uk and explain the rationale underpinning them":
        return [
            q(
                "Why do some countries require specific parasite treatments before pet travel?",
                ["To reduce the risk of introducing important parasites into new regions", "To improve tooth eruption before transport", "To prevent all bacterial skin infections", "To standardise vaccination intervals for rabbits"],
                0,
                "Correct. Travel requirements aim to reduce transboundary parasite spread.",
            ),
            q(
                "Which parasite is classically linked with mandatory pre-entry treatment in dogs for some destinations?",
                ["Echinococcus multilocularis", "Toxocara cati", "Otodectes cynotis", "Giardia duodenalis"],
                0,
                "Correct. Tapeworm treatment rules for certain destinations are aimed at reducing Echinococcus risk.",
            ),
        ]

    if lower == "identify the main bony prominences of the forelimb of the canine, equine and bovine species on bone specimens.":
        return [
            q(
                "Which bony prominence lies on the proximal ulna and forms the point of the elbow?",
                ["Olecranon", "Greater trochanter", "Calcaneal tuber", "Lateral malleolus"],
                0,
                "Correct. The olecranon is the prominent proximal projection of the ulna at the elbow.",
            ),
            q(
                "Which structure is a palpable prominence on the distal lateral humerus of the forelimb?",
                ["Lateral epicondyle", "Tibial tuberosity", "Ischiatic tuberosity", "Trochlear ridge of the talus"],
                0,
                "Correct. The lateral epicondyle is a key distal humeral prominence.",
            ),
        ]

    if lower == "apply anatomical knowledge of the forelimb bony prominences of the canine, equine and bovine species to radiographic interpretation.":
        return [
            q(
                "Why is recognition of normal bony prominences important when interpreting limb radiographs?",
                ["To avoid mistaking normal anatomy for pathology", "To replace positioning standards", "To determine blood type from the image", "To identify gastrointestinal foreign bodies"],
                0,
                "Correct. Familiarity with normal prominences helps distinguish anatomy from lesions or fractures.",
            ),
            q(
                "Which normal structure could appear as a projected prominence near the distal humerus on a forelimb radiograph?",
                ["Epicondyle", "Renal pelvis", "Acetabulum", "Femoral trochlea"],
                0,
                "Correct. Epicondyles are normal distal humeral prominences seen on limb radiographs.",
            ),
        ]

    if lower == "state the functions of the hoof.":
        return [
            q(
                "Which is a key function of the equine hoof?",
                ["Support and distribution of weight during locomotion", "Production of synovial fluid for the stifle", "Ventilation of the guttural pouch", "Secretion of digestive enzymes"],
                0,
                "Correct. The hoof supports weight and helps manage forces during movement.",
            ),
            q(
                "How does the hoof contribute to limb function during movement?",
                ["It helps absorb concussion and protect internal structures", "It anchors the patella to the tibia", "It generates respiratory pressure", "It stores bile between meals"],
                0,
                "Correct. The hoof dissipates forces and protects sensitive structures within the foot.",
            ),
        ]

    if lower == "describe the vascular and nerve supply to the foot.":
        return [
            q(
                "Which vessels are the main arterial supply to the equine foot?",
                ["Medial and lateral digital arteries", "Median arteries only", "External iliac arteries", "Circumflex humeral arteries"],
                0,
                "Correct. The equine foot is supplied primarily by the paired digital arteries.",
            ),
            q(
                "Which nerves are clinically relevant for desensitising the equine foot?",
                ["Medial and lateral palmar or plantar digital nerves", "Radial nerves only", "Phrenic nerves", "Facial nerves"],
                0,
                "Correct. Distal digital nerve branches are the key nerves for foot desensitisation.",
            ),
        ]

    if lower == "identify the main bony prominences of the hindlimb of the canine, equine and bovine species on bone specimens.":
        return [
            q(
                "Which hindlimb prominence forms the point of the hock?",
                ["Calcaneal tuber", "Olecranon", "Greater tubercle of the humerus", "Acromion"],
                0,
                "Correct. The calcaneal tuber is the major prominence of the hock.",
            ),
            q(
                "Which structure is a prominent attachment site on the proximal tibia?",
                ["Tibial tuberosity", "Lesser tubercle", "Supraglenoid tubercle", "Radial tuberosity"],
                0,
                "Correct. The tibial tuberosity is a key proximal tibial prominence.",
            ),
        ]

    if lower == "apply anatomical knowledge of the hindlimb bony prominences of the canine, equine and bovine species to radiographic interpretation.":
        return [
            q(
                "Why is it important to recognise the fabellae on a stifle radiograph?",
                ["They are normal sesamoid structures that should not be mistaken for fragments", "They indicate a fracture in every case", "They are only present in foals", "They are part of the tarsus rather than the stifle"],
                0,
                "Correct. Fabellae are normal sesamoids and can be mistaken for pathology if anatomy is not recognised.",
            ),
            q(
                "Which normal hindlimb bony prominence is commonly identified on a lateral stifle radiograph?",
                ["Tibial tuberosity", "Olecranon", "Scapular spine", "Medial epicondyle of the humerus"],
                0,
                "Correct. The tibial tuberosity is a normal landmark on stifle radiographs.",
            ),
        ]

    if lower == "discuss the factors that influence which sedatives and local anaesthetic agents can be administered to farm animals":
        return [
            q(
                "Which factor is especially important when selecting sedatives for food-producing animals?",
                ["Licensing status and withdrawal period", "Whether the animal is left- or right-handed", "The colour of the crush gate", "The owner's preferred stethoscope brand"],
                0,
                "Correct. Food-animal prescribing must consider licensing and food-chain withdrawal requirements.",
            ),
            q(
                "Which patient factor can alter sedative or local anaesthetic choice in farm animals?",
                ["Species and physiological status", "Horn colour alone", "Whether the animal is housed indoors only", "Pasture height"],
                0,
                "Correct. Species, pregnancy status, health, and procedure all affect drug choice.",
            ),
        ]

    if lower == "outline the major differences between the pharmacodynamics of alpha-2 adrenoreceptor agonists in farm animal species and companion animals":
        return [
            q(
                "Compared with many companion animals, how do ruminants often respond to alpha-2 agonists?",
                ["They are generally more sensitive and may require lower doses", "They are completely resistant to sedation", "They show no cardiovascular effects", "They always need higher doses than horses and dogs"],
                0,
                "Correct. Ruminants are often more sensitive to alpha-2 agonists than companion animals.",
            ),
            q(
                "Which adverse effect is particularly relevant when using alpha-2 agonists in ruminants?",
                ["Risk of bloat and regurgitation", "Guaranteed hyperthyroidism", "Corneal ulceration in every case", "Suppression of erythropoiesis"],
                0,
                "Correct. Reduced rumen motility and recumbency can increase bloat and regurgitation risk.",
            ),
        ]

    if lower == "apply a small animal paw bandage":
        return [
            q(
                "What is a key principle when applying a paw bandage?",
                ["Include padding and protect the toes while avoiding excessive constriction", "Leave the toes completely hidden so swelling cannot be monitored", "Apply the outer layer directly to the skin with no padding", "Tighten until the bandage cannot move at all"],
                0,
                "Correct. Good bandages protect tissues while allowing monitoring for swelling or slipping.",
            ),
            q(
                "Why are the toes often left visible when practical in a paw bandage?",
                ["To monitor swelling, perfusion, and position", "To increase contamination of the bandage", "To reduce the need for padding", "To make removal impossible"],
                0,
                "Correct. Visible toes help identify vascular compromise or bandage failure early.",
            ),
        ]

    if lower == "describe the common bandaging mistakes, their consequences and how to avoid them; perform anal gland expression using a canine model; introduce a stomach tube/pump to an adult cow for administration of fluid therapy using a model; safely place simple interrupted sutures in a standing leg model.":
        return [
            q(
                "Which bandaging mistake most directly risks pressure injury and distal swelling?",
                ["Applying the bandage too tightly or unevenly", "Using too much padding under even tension", "Checking the bandage daily", "Protecting pressure points"],
                0,
                "Correct. Uneven or excessive pressure can compromise circulation and damage tissue.",
            ),
            q(
                "What is a key safety point when passing a stomach tube in an adult cow?",
                ["Confirm the tube is in the oesophagus and not the trachea before administering fluid", "Advance the tube without restraint or head control", "Use maximal force if resistance is felt", "Ignore coughing during passage"],
                0,
                "Correct. Correct placement is essential to avoid aspiration and iatrogenic injury.",
            ),
        ]

    if lower == "describe the procedures that should be undertaken when sending clinical samples to a lab":
        return [
            q(
                "What is essential before submitting a clinical sample to a laboratory?",
                ["Correct labelling, packaging, and completion of the submission form", "Leaving the sample tube unlabelled to avoid bias", "Removing all patient identifiers from the form", "Sending samples without considering transport conditions"],
                0,
                "Correct. Accurate identification, paperwork, and suitable packaging are essential.",
            ),
            q(
                "Why is leak-proof packaging important for clinical samples?",
                ["To protect handlers, preserve the sample, and comply with transport requirements", "To make refrigeration unnecessary", "To improve stain uptake during cytology", "To avoid recording the sender's details"],
                0,
                "Correct. Safe packaging protects people and sample integrity.",
            ),
        ]

    if lower == "discuss what types of ppe may be appropriate in certain situations":
        return [
            q(
                "Which PPE is particularly relevant when there is a splash risk from bodily fluids or chemicals?",
                ["Gloves and eye or face protection", "Ear tags only", "Lead ropes only", "Hoof testers only"],
                0,
                "Correct. Gloves and eye/face protection are important where splash exposure is possible.",
            ),
            q(
                "What should guide the choice of PPE in practice?",
                ["The specific hazard and level of exposure risk", "Only personal preference", "Only the species being handled", "What was used in the last case regardless of risk"],
                0,
                "Correct. PPE should be matched to the actual hazard after risk assessment.",
            ),
        ]

    if lower == "recognise and explain that there are legislative requirements for antemortem inspection, and that failure to follow these has the potential to lead to increased waste; be able to explain the roles and responsibilities, especially the role of the veterinarian":
        return [
            q(
                "Why is antemortem inspection legally important in the food chain?",
                ["It supports animal welfare, public health, and correct decisions on fitness for slaughter", "It only determines carcass dressing technique", "It replaces post-mortem inspection completely", "It is optional if animals appear healthy"],
                0,
                "Correct. Antemortem inspection has legal and public-health significance before slaughter.",
            ),
            q(
                "What is a key role of the veterinarian in antemortem inspection?",
                ["Identify animals unfit for slaughter and ensure legal and welfare requirements are met", "Perform only carcass cutting", "Approve every animal regardless of condition", "Focus only on herd fertility records"],
                0,
                "Correct. The veterinarian has responsibilities around fitness, disease suspicion, and regulatory compliance.",
            ),
        ]

    if lower == "be able to list the six purposes of antemortem inspection and summarise each":
        return [
            q(
                "Which is one purpose of antemortem inspection?",
                ["To identify animals that may compromise food safety or welfare", "To estimate the retail price of the carcass", "To assign a show-jumping score", "To determine radiographic projection angles"],
                0,
                "Correct. Antemortem inspection screens for welfare and public-health concerns before slaughter.",
            ),
            q(
                "Why can antemortem inspection reduce waste?",
                ["It allows earlier identification and appropriate handling of affected animals", "It guarantees all carcasses are condemned", "It replaces the need for traceability", "It prevents all bruising during transport"],
                0,
                "Correct. Appropriate early decisions can reduce avoidable waste and improve handling.",
            ),
        ]

    if lower == "recognise that spectrum of activity varies between drugs and be able to interpret information about an individual drug’s spectrum of activity.":
        return [
            q(
                "What does an antibacterial drug's spectrum of activity describe?",
                ["The range of bacterial organisms it is active against", "The degree of sedation it causes", "Its rate of renal elimination only", "Its legal classification in food animals only"],
                0,
                "Correct. Spectrum describes which bacteria are likely to be susceptible.",
            ),
            q(
                "Why does spectrum matter when selecting an antibacterial?",
                ["It helps match the drug to likely pathogens while limiting unnecessary collateral selection pressure", "It determines the route of surgery", "It predicts anaesthetic depth", "It replaces all culture and susceptibility testing"],
                0,
                "Correct. Drug choice should reflect likely pathogens and stewardship considerations.",
            ),
        ]

    if lower == "explain the limitations of the natural drug benzylpenicillin and the ways in which these problems have been overcome by developing semisynthetic derivatives of this parent compound and co-administration of clavulanic acid.":
        return [
            q(
                "Why is benzylpenicillin not effective against many beta-lactamase-producing bacteria?",
                ["It can be inactivated by beta-lactamase enzymes", "It cannot bind any bacterial penicillin-binding proteins", "It only acts inside mammalian cells", "It is active only against viruses"],
                0,
                "Correct. Beta-lactamase production is a major limitation of benzylpenicillin.",
            ),
            q(
                "What is the purpose of combining amoxicillin with clavulanic acid?",
                ["Clavulanic acid inhibits some beta-lactamases and protects the beta-lactam antibiotic", "Clavulanic acid increases glomerular filtration rate", "Clavulanic acid replaces the need for correct dosing", "Clavulanic acid converts the drug into a macrolide"],
                0,
                "Correct. Clavulanate is a beta-lactamase inhibitor used to broaden coverage against susceptible beta-lactamase producers.",
            ),
        ]

    if lower == "describe the biochemistry of protein folding and protein structure and how this explains the nature of prion diseases.":
        return [
            q(
                "What makes prion diseases unusual compared with many infectious diseases?",
                ["The infectious agent is a misfolded protein rather than a conventional organism with nucleic acid", "They are caused by protozoa in neural tissue", "They always produce suppurative inflammation", "They are confined to the respiratory tract"],
                0,
                "Correct. Prion diseases are associated with abnormal protein conformation rather than conventional pathogens.",
            ),
            q(
                "How does abnormal prion protein promote disease?",
                ["It induces further misfolding of normal prion protein and accumulates in tissue", "It directly lyses erythrocytes in circulation", "It blocks acetylcholine receptors at the neuromuscular junction", "It acts as a bacterial toxin in the gut"],
                0,
                "Correct. Pathogenic prion protein promotes further misfolding and tissue accumulation.",
            ),
        ]

    if lower == "summarise the general terms and the control measures that apply now and have been applied in the past and recognise their impact on sustainable food production.":
        return [
            q(
                "Which measure has been important in controlling transmissible spongiform encephalopathies in livestock?",
                ["Restrictions on specified risk materials and feed controls", "Routine hoof trimming of all adults", "Universal prophylactic antibiotic treatment", "Mandatory sedation before transport"],
                0,
                "Correct. Feed controls and removal of specified risk materials were central to control programmes.",
            ),
            q(
                "Why do TSE control measures matter for sustainable food production?",
                ["They protect public confidence, animal health, and food-chain safety", "They only affect laboratory reporting style", "They sit outside trade or food safety", "They apply only to companion animals"],
                0,
                "Correct. Disease control measures support safe, trusted, and sustainable production systems.",
            ),
        ]

    if lower == "describe the structure of mammalian bones.":
        return [
            q(
                "Which tissue covers the external surface of most bones and contains cells important for growth and repair?",
                ["Periosteum", "Endosteum", "Pericardium", "Parietal pleura"],
                0,
                "Correct. The periosteum is the outer fibrous and osteogenic covering of bone.",
            ),
            q(
                "Which part of a long bone primarily contains trabecular bone and marrow at each end?",
                ["Epiphysis", "Diaphysis", "Metaphyseal scar only", "Nutrient foramen"],
                0,
                "Correct. The epiphyses contain abundant cancellous bone and marrow spaces.",
            ),
        ]

    if lower == "state the anaesthetic risk in different species/ breeds and explain how epidemiological studies have influenced practice.":
        return [
            q(
                "Why does species or breed matter when assessing anaesthetic risk?",
                ["Different species and breeds have differing susceptibilities, airway issues, and physiological risks", "Anaesthetic risk is identical in all veterinary patients", "Only patient age matters", "Breed affects surgery but not anaesthesia"],
                0,
                "Correct. Signalment can alter airway, cardiovascular, metabolic, and recovery risk.",
            ),
            q(
                "How have epidemiological studies influenced anaesthetic practice?",
                ["By identifying risk factors associated with poorer outcomes and informing safer protocols", "By proving all anaesthetic drugs have the same safety profile", "By replacing monitoring during anaesthesia", "By making patient assessment unnecessary"],
                0,
                "Correct. Outcome studies help clinicians target preventable risk factors and improve practice.",
            ),
        ]

    if lower == "explain the movements of the stifle joint and relate this to ligament placement.":
        return [
            q(
                "Which motion is most prominent at the stifle during normal limb movement?",
                ["Flexion and extension", "Circumduction as the primary normal movement", "Axial rotation as the main movement in every phase", "Complete lateral translation"],
                0,
                "Correct. Flexion and extension are the main movements of the stifle.",
            ),
            q(
                "Why are cruciate ligaments important in the stifle?",
                ["They limit abnormal cranial-caudal translation and rotational instability", "They attach the patella directly to the tibia", "They are the primary flexor muscles of the joint", "They supply the articular cartilage with blood"],
                0,
                "Correct. Cruciate ligaments stabilise the stifle against abnormal translation and rotation.",
            ),
        ]

    if lower == "describe the course of the main blood vessels and apply this anatomy to blood sampling, pulse palpation, and i/v cannulation":
        return [
            q(
                "Which vessel is commonly used for intravenous access in the hindlimb region of small animals?",
                ["Lateral saphenous vein", "Femoral artery", "External iliac artery", "Popliteal artery"],
                0,
                "Correct. The lateral saphenous vein is a common site for venous access in the hindlimb.",
            ),
            q(
                "Why is knowledge of femoral vessel anatomy clinically useful?",
                ["It supports pulse palpation, safe sampling, and avoidance of iatrogenic damage", "It only matters for orthopaedic implant placement", "It eliminates the need for restraint", "It is irrelevant to vascular access"],
                0,
                "Correct. Anatomical knowledge underpins safe and effective vascular procedures.",
            ),
        ]

    if lower == "outline when performing procedures under sedation may be appropriate in small animal practice":
        return [
            q(
                "When is sedation often appropriate instead of general anaesthesia?",
                ["For selected short, minimally invasive procedures in suitable stable patients", "For all abdominal exploratory surgery", "Whenever endotracheal intubation is impossible", "Only in animals under six months old"],
                0,
                "Correct. Sedation can be suitable for some short procedures where full anaesthesia is unnecessary.",
            ),
            q(
                "Which factor argues against performing a procedure under sedation alone?",
                ["The procedure is painful or requires absolute immobility and airway control", "The procedure is brief and minimally invasive", "The patient is calm and systemically stable", "The team has appropriate monitoring available"],
                0,
                "Correct. More painful or riskier procedures often require general anaesthesia rather than sedation alone.",
            ),
        ]

    if lower == "outline why correct restraint and patient positioning is important":
        return [
            q(
                "Why is correct restraint important during anaesthetic induction?",
                ["It improves safety for the patient and staff and reduces stress or injury", "It replaces the need for premedication", "It guarantees intubation without skill", "It is only important in horses"],
                0,
                "Correct. Good restraint reduces avoidable injury and facilitates smooth induction.",
            ),
            q(
                "Why does positioning matter once anaesthesia is induced?",
                ["It influences airway patency, ventilation, circulation, and pressure injury risk", "It only affects cosmetic appearance", "It does not matter once the animal is unconscious", "It is only relevant during recovery"],
                0,
                "Correct. Positioning can significantly affect physiology and complication risk under anaesthesia.",
            ),
        ]

    if lower == "describe how to achieve halsted’s principles through appropriate:; incisions; dissections; haemostasis; tissue retraction; tissue handling; lavage and suction":
        return [
            q(
                "Which practice best reflects Halsted's principles during tissue handling?",
                ["Gentle handling with minimal trauma and good respect for blood supply", "Repeated crushing with instruments to speed exposure", "Avoiding haemostasis until closure", "Using maximal retraction force throughout surgery"],
                0,
                "Correct. Gentle tissue handling and preservation of blood supply are core Halsted principles.",
            ),
            q(
                "Why is haemostasis important in achieving Halsted's principles?",
                ["It improves visibility and reduces tissue trauma, contamination, and dead space", "It is mainly cosmetic and not clinically important", "It should be delayed until the end of surgery", "It replaces lavage in contaminated wounds"],
                0,
                "Correct. Effective haemostasis supports atraumatic, efficient surgery.",
            ),
        ]

    if lower == "explain the effect of the veterinary surgeons (practice by students) (amendment) regulations 1993 on those restrictions":
        return [
            q(
                "What is the main effect of the student-practice regulations on veterinary restrictions?",
                ["They define circumstances in which students may perform certain acts under supervision", "They allow unsupervised surgery by any student", "They remove the need for professional accountability", "They apply only to farm assurance schemes"],
                0,
                "Correct. The regulations specify limited supervised circumstances for student practice.",
            ),
            q(
                "Why is supervision central to student practice under the regulations?",
                ["Because legal permission depends on appropriate oversight and responsibility", "Because supervision is optional once the student has observed one case", "Because supervision applies only to laboratory work", "Because it replaces competence assessment"],
                0,
                "Correct. Student practice is tied to supervision and professional responsibility.",
            ),
        ]

    if lower == "explain the relevance of rcvs supporting guidance –19. treatment of animals by unqualified persons to that piece of legislation; consult and interpret the code of professional conduct for veterinary surgeons and the supporting guidance":
        return [
            q(
                "Why is RCVS supporting guidance relevant to treatment by unqualified persons?",
                ["It helps interpret legal and professional boundaries around delegated or restricted acts", "It replaces all statutory law", "It allows any owner to perform surgery", "It applies only to laboratory animal licensing"],
                0,
                "Correct. Supporting guidance helps clinicians interpret how legislation applies in practice.",
            ),
            q(
                "Why should veterinary surgeons consult the Code of Professional Conduct in these situations?",
                ["To ensure delegation, supervision, and decision-making remain professionally defensible", "To avoid documenting decisions", "To bypass consent discussions", "To remove the need for case assessment"],
                0,
                "Correct. Professional conduct guidance supports safe, lawful, and accountable practice.",
            ),
        ]

    if lower == "summarise the major causes of bovine respiratory disease (brd) in calve:; pi3; rsv; bhv-1/ibr; mycoplasma spp; pasteurella; mannheimia; histophilus":
        return [
            q(
                "Which bacterial pathogen is a major component of bovine respiratory disease complexes in calves?",
                ["Mannheimia haemolytica", "Staphylococcus pseudintermedius", "Clostridium tetani", "Corynebacterium diphtheriae"],
                0,
                "Correct. Mannheimia haemolytica is a major bacterial contributor to BRD.",
            ),
            q(
                "Which viruses are important primary contributors to BRD in calves?",
                ["PI3, RSV, and BHV-1", "Rabies and canine distemper virus", "Equine influenza and EHV-1", "FMDV and bluetongue only"],
                0,
                "Correct. PI3, RSV, and BHV-1 are key viral players in BRD.",
            ),
        ]

    if lower == "describe the diagnosis, treatment and prevention of brd in calves including the use of vaccines":
        return [
            q(
                "Which management step is important in prevention of bovine respiratory disease in calves?",
                ["Optimising housing, ventilation, and vaccination strategy", "Increasing stocking density wherever possible", "Avoiding colostrum management discussions", "Using antibiotics as the only preventive measure"],
                0,
                "Correct. BRD prevention depends on management, biosecurity, and appropriate vaccination.",
            ),
            q(
                "Why are vaccines used in calf pneumonia control programmes?",
                ["To reduce disease risk as part of a wider herd prevention strategy", "To replace all need for colostrum intake", "To guarantee no calf will ever become infected", "To eliminate the need for diagnosis in sick calves"],
                0,
                "Correct. Vaccines help reduce BRD burden but work best alongside good management.",
            ),
        ]

    if lower == "describe how to select, place and manage a chest drain, including the recognition and management of associated complications​":
        return [
            q(
                "What is a common indication for chest drain placement in small animals?",
                ["Need for repeated drainage of pleural air or fluid", "Routine treatment of cystitis", "Stabilisation of a patellar luxation", "Removal of a gastric foreign body"],
                0,
                "Correct. Chest drains are used when the pleural space needs repeated decompression or drainage.",
            ),
            q(
                "Which complication should be monitored after chest drain placement?",
                ["Kinking, blockage, dislodgement, or introduction of infection", "Immediate pyometra", "Pulmonary ossification", "Rumen tympany"],
                0,
                "Correct. Drain function and placement-related complications require close monitoring.",
            ),
        ]

    if lower == "briefly describe the clinical signs, diagnosis and treatment of the following surgical thoracic conditions:; diaphragmatic rupture​; pyothorax​; pericardial effusions​; pulmonary neoplasia; mediastinal mass​; spontaneous pneumothorax​; thoracic oesophageal fbs​; peritoneo-pericardial diaphragmatic hernia (ppdh)":
        return [
            q(
                "Which condition commonly causes muffled heart sounds and may require pericardiocentesis?",
                ["Pericardial effusion", "Pyothorax", "Mediastinal mass only", "Thoracic oesophageal foreign body only"],
                0,
                "Correct. Pericardial effusion can cause muffled heart sounds and may require drainage.",
            ),
            q(
                "Which thoracic condition involves abdominal contents within the pericardial sac?",
                ["Peritoneopericardial diaphragmatic hernia", "Spontaneous pneumothorax", "Pulmonary neoplasia", "Pyothorax"],
                0,
                "Correct. PPDH is the congenital communication allowing abdominal contents into the pericardial sac.",
            ),
        ]

    if lower == "briefly describe clinical signs, aetiopathogenesis, diagnostic approach and treatment options for selected nasal and paranasal disorders (primary sinusitis, secondary sinusitis, facial trauma, sinus cyst, ethmoid haematoma)":
        return [
            q(
                "Which sign is commonly associated with equine sinus disease?",
                ["Unilateral nasal discharge", "Bilateral rear-limb ataxia", "Polyuria and polydipsia", "Generalised alopecia"],
                0,
                "Correct. Unilateral nasal discharge is a common feature of sinus disease in horses.",
            ),
            q(
                "Which lesion is a recognised cause of equine nasal bleeding and upper airway signs?",
                ["Progressive ethmoid haematoma", "Pulpy kidney", "Discospondylitis", "Pyometra"],
                0,
                "Correct. Progressive ethmoid haematoma is a classic equine nasal/paranasal disorder.",
            ),
        ]

    if lower == "briefly describe clinical signs, aetiopathogenesis, diagnostic approach and treatment options for selected guttural pouch disorders (guttural pouch empyema, guttural pouch mycosis)":
        return [
            q(
                "Which guttural pouch disorder can cause severe epistaxis due to vascular erosion?",
                ["Guttural pouch mycosis", "Guttural pouch tympany", "Sinus cyst", "Ethmoid haematoma"],
                0,
                "Correct. Guttural pouch mycosis can erode major arteries and cause life-threatening haemorrhage.",
            ),
            q(
                "Which material commonly accumulates in guttural pouch empyema?",
                ["Purulent exudate", "Pericardial fluid", "Synovial fluid", "Bile"],
                0,
                "Correct. Empyema is characterised by accumulation of purulent material in the pouch.",
            ),
        ]

    if lower == "define the common calcanean tendon and describe its components.":
        return [
            q(
                "Which structure is commonly included in the common calcanean tendon?",
                ["Tendon of the gastrocnemius muscle", "Patellar ligament", "Long digital extensor tendon", "Deep digital flexor tendon in all species as the only component"],
                0,
                "Correct. The gastrocnemius tendon is a major component of the common calcanean tendon.",
            ),
            q(
                "What is the common calcanean tendon functionally analogous to in humans?",
                ["The Achilles tendon", "The cruciate ligament", "The nuchal ligament", "The round ligament of the femur"],
                0,
                "Correct. The common calcanean tendon is the veterinary equivalent of the Achilles tendon.",
            ),
        ]

    if lower == "define 'spectrum of activity' (in relation to antibacterial drugs)":
        return [
            q(
                "What does the spectrum of activity of an antibacterial describe?",
                ["The range of bacterial organisms against which it is active", "The duration of anaesthesia it produces", "The number of doses in a bottle", "The likelihood of causing emesis"],
                0,
                "Correct. Spectrum of activity refers to the organisms likely to be susceptible.",
            ),
            q(
                "Which statement best describes a narrow-spectrum antibacterial?",
                ["It is active against a more limited range of bacteria", "It is always ineffective clinically", "It is active against all bacteria and fungi", "It cannot be used with culture results"],
                0,
                "Correct. Narrow-spectrum drugs act against a smaller range of organisms.",
            ),
        ]

    if lower == "define the terms crystalloid, colloid, hypertonic, isotonic and hypotonic when referring to fluid therapy types and list their common indications":
        return [
            q(
                "Which fluid type contains small solutes that readily move across semipermeable membranes?",
                ["Crystalloid", "Colloid", "Whole blood", "Packed red cells"],
                0,
                "Correct. Crystalloids contain small solutes and distribute according to membrane permeability.",
            ),
            q(
                "What is a key feature of a hypertonic fluid?",
                ["It has a higher effective osmolality than plasma and draws water into the intravascular space", "It has identical tonicity to plasma", "It remains confined to the vascular space because of large proteins", "It is used only for nutritional support"],
                0,
                "Correct. Hypertonic fluids shift water into the intravascular compartment.",
            ),
        ]

    if lower == "define the keys terms (sterilisation, disinfection) etc as to how they work and what is killed by each method":
        return [
            q(
                "Which process aims to destroy all microbial life including bacterial spores?",
                ["Sterilisation", "Disinfection", "Antisepsis", "Cleaning only"],
                0,
                "Correct. Sterilisation is intended to eliminate all forms of microbial life, including spores.",
            ),
            q(
                "How does disinfection differ from sterilisation?",
                ["Disinfection reduces or eliminates many pathogens but may not destroy spores", "Disinfection destroys prions and spores in every setting", "Disinfection applies only to living tissue", "Disinfection is identical to aseptic technique"],
                0,
                "Correct. Disinfection is less absolute than sterilisation and may not kill spores.",
            ),
        ]

    if lower == "define oedema, hyperaemia (active and passive), aberrant haemostasis (haemorrhage, clotting disorders and thrombosis) embolism and hypoperfusion.":
        return [
            q(
                "What is oedema?",
                ["Excess fluid accumulation in the interstitium or body cavities", "An increase in red cell mass only", "A localised collection of neutrophils only", "A reduction in blood flow causing pallor"],
                0,
                "Correct. Oedema is abnormal excess fluid in tissues or cavities.",
            ),
            q(
                "How does active hyperaemia differ from passive hyperaemia (congestion)?",
                ["Active hyperaemia reflects increased arterial inflow, whereas passive hyperaemia reflects impaired venous outflow", "Active hyperaemia is caused only by thrombosis and passive hyperaemia only by inflammation", "They are identical processes with different names", "Passive hyperaemia means loss of plasma proteins into tissue"],
                0,
                "Correct. Active hyperaemia is arterial; passive hyperaemia is venous congestion.",
            ),
        ]

    if lower == "define fertility, sterility and infertility":
        return [
            q(
                "Which term describes complete inability to reproduce?",
                ["Sterility", "Fertility", "Subfertility", "Parturition"],
                0,
                "Correct. Sterility refers to complete inability to produce offspring.",
            ),
            q(
                "How does infertility differ from fertility?",
                ["Infertility refers to reduced or unsuccessful reproductive performance, whereas fertility is the ability to reproduce successfully", "They mean exactly the same thing", "Infertility refers only to male animals", "Fertility means absence of oestrus behaviour"],
                0,
                "Correct. Fertility is reproductive success; infertility reflects failure or reduced ability.",
            ),
        ]

    if lower == "define subclinical and clinical mastitis and the diagnosis of these conditions":
        return [
            q(
                "Which feature best distinguishes clinical from subclinical mastitis?",
                ["Clinical mastitis has visible udder or milk abnormalities, whereas subclinical mastitis does not", "Subclinical mastitis always causes systemic collapse", "Clinical mastitis is diagnosed only by culture and never by examination", "Subclinical mastitis only occurs in dry cows"],
                0,
                "Correct. Clinical mastitis has visible signs; subclinical mastitis does not.",
            ),
            q(
                "Which test is commonly used to help detect subclinical mastitis at herd level?",
                ["Somatic cell count", "ACTH stimulation test", "Schirmer tear test", "Faecal flotation"],
                0,
                "Correct. Somatic cell count is a key tool for detecting subclinical mastitis.",
            ),
        ]

    if lower == "define the terms lymphatic vessels and lymph node.":
        return [
            q(
                "What is the main function of lymphatic vessels?",
                ["Return interstitial fluid and immune cells toward the venous circulation", "Generate erythrocytes in the medulla", "Produce bile for fat digestion", "Conduct action potentials from skeletal muscle"],
                0,
                "Correct. Lymphatic vessels drain interstitial fluid and transport lymph and immune cells.",
            ),
            q(
                "What best describes a lymph node?",
                ["An encapsulated lymphoid organ that filters lymph", "A branch of the thoracic duct within bone marrow", "A vascular sinus in the spleen", "A tendon sheath around a joint"],
                0,
                "Correct. Lymph nodes are encapsulated lymphoid organs that filter lymph and support immune responses.",
            ),
        ]

    if lower == "define the diagnostic techniques that can be used to further investigate cardiac function":
        return [
            q(
                "Which diagnostic technique directly evaluates cardiac electrical activity?",
                ["Electrocardiography", "Thoracic percussion", "Centesis of the pleural cavity", "Faecal egg counting"],
                0,
                "Correct. ECG assesses the heart's electrical activity.",
            ),
            q(
                "Which technique is most useful for assessing chamber size, valve motion, and blood flow in the heart?",
                ["Echocardiography", "Arthroscopy", "Abdominal radiography", "Laryngoscopy"],
                0,
                "Correct. Echocardiography is central to structural and functional cardiac assessment.",
            ),
        ]

    if lower == "define when additional diagnostic techniques should be employed in a horse with a murmur":
        return [
            q(
                "When is echocardiography particularly indicated in a horse with a murmur?",
                ["When the murmur is loud, accompanied by clinical signs, or suspected to be pathologic", "Only when the horse is under one year old", "Only when no murmur can be heard", "Only after an abdominal ultrasound"],
                0,
                "Correct. Additional investigation is indicated when the murmur may reflect significant cardiac disease.",
            ),
            q(
                "Why are additional cardiac diagnostics not required for every equine murmur?",
                ["Some murmurs are physiologic or clinically insignificant, so investigation should be guided by case context", "Because murmurs are never important in horses", "Because ECG alone diagnoses all structural disease", "Because horses cannot undergo echocardiography"],
                0,
                "Correct. The need for investigation depends on the murmur and the horse's overall clinical picture.",
            ),
        ]

    if lower == "define when additional diagnostic techniques should be employed in a horse with an arrhythmia; briefly list the treatment options for atrial fibrillation":
        return [
            q(
                "Which arrhythmia in horses commonly prompts further work-up and may be treated medically or electrically?",
                ["Atrial fibrillation", "Sinus tachycardia during exercise", "Physiological second-degree AV block at rest", "Transient respiratory sinus arrhythmia in dogs"],
                0,
                "Correct. Atrial fibrillation is a common clinically important equine arrhythmia.",
            ),
            q(
                "Which treatment option may be used for atrial fibrillation in horses?",
                ["Pharmacologic cardioversion with quinidine", "Routine loop diuretics as sole therapy", "Permanent tracheostomy", "Intramammary antibiotics"],
                0,
                "Correct. Quinidine is a recognised treatment for atrial fibrillation in suitable cases.",
            ),
        ]

    if lower == "define the diagnostic techniques available to further evaluate the respiratory tract; differentiate the most suitable diagnostic techniques for specific components of the respiratory tract based on clinical presentation":
        return [
            q(
                "Which technique allows direct visual examination of the equine upper airway?",
                ["Endoscopy", "Peritoneal lavage", "Cystoscopy of the urinary bladder", "Bone marrow aspiration"],
                0,
                "Correct. Endoscopy is central to visual assessment of the upper respiratory tract.",
            ),
            q(
                "Which technique is especially useful for evaluating the lungs and pleural space rather than the nasal passages?",
                ["Thoracic ultrasonography", "Otoscopy", "Ophthalmoscopy", "Rectal palpation"],
                0,
                "Correct. Thoracic ultrasound is useful for pleural and peripheral pulmonary disease assessment.",
            ),
        ]

    if title_lower == "the lame pup":
        if "osteochondritis dissecans" in lower:
            return [
                q(
                    "What lesion develops when abnormal articular cartilage separates from underlying bone in osteochondritis dissecans?",
                    ["A cartilage flap", "A fibrous tendon contracture", "A meniscal tear", "A periosteal callus"],
                    0,
                    "Correct. Osteochondritis dissecans produces a flap or fragment of diseased cartilage.",
                ),
                q(
                    "Osteochondritis dissecans is most closely linked to failure of which developmental process?",
                    ["Endochondral ossification", "Wallerian degeneration", "Granulation tissue maturation", "Haematopoiesis"],
                    0,
                    "Correct. OCD is associated with disturbed endochondral ossification in growing animals.",
                ),
            ]
        if "cat humerus and scapula" in lower or "bony anatomy" in lower:
            return [
                q(
                    "Which feline scapular feature is absent in the dog and is commonly highlighted in species comparison?",
                    ["Suprahamate process", "Olecranon tuber", "Lateral malleolus", "Tibial tuberosity"],
                    0,
                    "Correct. The feline scapula has a suprahamate process not present in the dog.",
                ),
                q(
                    "Why is species-specific knowledge of humeral and scapular anatomy important clinically?",
                    ["It improves interpretation of radiographs and orthopaedic assessment", "It only affects liver palpation", "It is irrelevant once the animal is anaesthetised", "It is useful only for hoof trimming"],
                    0,
                    "Correct. Orthopaedic interpretation depends on recognising normal species differences.",
                ),
            ]
        if "innervation of the muscles of the brachium and antebrachium" in lower:
            return [
                q(
                    "Which nerve supplies the triceps brachii?",
                    ["Radial nerve", "Median nerve", "Ulnar nerve", "Femoral nerve"],
                    0,
                    "Correct. The triceps brachii is supplied by the radial nerve.",
                ),
                q(
                    "Which nerve is particularly important for flexor muscles on the caudomedial antebrachium?",
                    ["Median nerve", "Radial nerve", "Axillary nerve", "Sciatic nerve"],
                    0,
                    "Correct. The median nerve is a major motor supply to antebrachial flexors.",
                ),
            ]
        if "elbow dysplasia" in lower or "developmental elbow diseases" in lower:
            return [
                q(
                    "Which lesion is classically included within canine elbow dysplasia?",
                    ["Fragmented medial coronoid process", "Patellar luxation", "Mitral valve dysplasia", "Pancreatic necrosis"],
                    0,
                    "Correct. Fragmented medial coronoid process is one of the classic elbow dysplasia lesions.",
                ),
                q(
                    "How can rapid growth and inappropriate nutrition increase the risk of developmental elbow disease?",
                    ["They can increase abnormal loading and mismatch during joint development", "They eliminate all hereditary influence", "They prevent cartilage injury", "They affect only the shoulder joint"],
                    0,
                    "Correct. Growth rate and nutrition can worsen the biomechanical and developmental factors involved in elbow disease.",
                ),
            ]
        if "screening schemes for orthopaedic disease" in lower:
            return [
                q(
                    "What is the main purpose of canine hip and elbow screening schemes?",
                    ["To assess breeding animals for inherited orthopaedic disease risk", "To determine anaesthetic depth", "To replace all clinical examination", "To diagnose every cause of lameness without imaging"],
                    0,
                    "Correct. Screening schemes are used to help reduce inherited joint disease risk in breeding populations.",
                ),
                q(
                    "Why are screening scores relevant when selecting breeding dogs?",
                    ["They help reduce propagation of inherited musculoskeletal disease risk", "They guarantee unaffected offspring", "They are only used after fracture repair", "They have no welfare significance"],
                    0,
                    "Correct. Screening supports more informed breeding choices and welfare outcomes.",
                ),
            ]
        if "ethical implications of breeding" in lower:
            return [
                q(
                    "Why is breeding from animals with inherited orthopaedic risk ethically problematic?",
                    ["It may perpetuate avoidable disease and welfare compromise in offspring", "It only affects cosmetic appearance", "It is relevant only to show ring success", "It removes the need for owner consent"],
                    0,
                    "Correct. Ethical concerns centre on preventable suffering and inherited disease burden.",
                ),
                q(
                    "Which principle best supports responsible breeding decisions in dogs with inherited disease risk?",
                    ["Prioritising welfare over short-term appearance or commercial gain", "Ignoring health data if the animal is popular", "Breeding only from the fastest-growing animals", "Assuming all screening tests are irrelevant"],
                    0,
                    "Correct. Responsible breeding should prioritise long-term animal welfare.",
                ),
            ]
        if "pain can influence an animals behaviour" in lower:
            return [
                q(
                    "How can pain affect behaviour during orthopaedic examination?",
                    ["It can make the animal more guarded, reactive, or resistant to manipulation", "It always causes sedation", "It eliminates all lameness", "It only changes appetite and not behaviour"],
                    0,
                    "Correct. Pain often changes posture, cooperation, and reaction to handling.",
                ),
                q(
                    "How should examination technique change if pain is suspected?",
                    ["Handle the patient gently and plan the exam to minimise distress and exacerbation", "Increase restraint force immediately", "Avoid all observation and proceed directly to surgery", "Ignore behavioural responses because they may mislead the exam"],
                    0,
                    "Correct. Examination should be adapted to reduce pain and improve safety.",
                ),
            ]
        if "positioning for craniocaudal" in lower or "mediolateral elbow radiographs" in lower:
            return [
                q(
                    "Which projection is commonly used to assess elbow congruity and periarticular structures in small animals?",
                    ["Mediolateral elbow view", "Ventrodorsal pelvis view", "Dorsopalmar carpal skyline only", "Lateral skull view"],
                    0,
                    "Correct. Mediolateral and craniocaudal elbow views are standard elbow projections.",
                ),
                q(
                    "Why is careful positioning important for elbow radiographs?",
                    ["Poor positioning can obscure or mimic elbow lesions and reduce diagnostic quality", "It only affects image brightness", "It is irrelevant once exposure is correct", "It matters only in CT"],
                    0,
                    "Correct. Accurate positioning is essential to interpret elbow radiographs reliably.",
                ),
            ]
        if "lateral elbow radiograph identify" in lower or "craniocaudal elbow radiograph identify" in lower:
            return [
                q(
                    "Which process projects proximally from the ulna and is identified on elbow radiographs?",
                    ["Anconeal process", "Acetabular notch", "Lesser trochanter", "Calcaneal tuber"],
                    0,
                    "Correct. The anconeal process is a key ulnar landmark on elbow radiographs.",
                ),
                q(
                    "The medial coronoid process belongs to which bone?",
                    ["Ulna", "Radius", "Humerus", "Scapula"],
                    0,
                    "Correct. The medial coronoid process is part of the proximal ulna.",
                ),
            ]
        if "sclerosis" in lower or "fissure lines" in lower or "ct findings" in lower:
            return [
                q(
                    "In CT assessment of elbow dysplasia, what does sclerosis usually indicate?",
                    ["Increased bone opacity or density", "Gas accumulation in the joint", "Loss of all cortical bone", "Soft tissue mineralisation of the lungs"],
                    0,
                    "Correct. Sclerosis refers to increased radiographic or CT opacity of bone.",
                ),
                q(
                    "What can a fissure line in the medial coronoid region suggest?",
                    ["A crack or incomplete separation associated with developmental elbow disease", "A normal growth plate of the scapula", "A vascular channel in the humerus", "A tendon sheath artefact"],
                    0,
                    "Correct. Fissure lines may indicate coronoid pathology associated with elbow dysplasia.",
                ),
            ]
        if "with reference to elbow dysplasia" in lower and "computed tomography" in lower:
            return [
                q(
                    "Compared with radiography, what is a major advantage of CT when assessing canine elbow dysplasia?",
                    ["It provides cross-sectional detail that improves detection of lesions such as fragmented medial coronoid process", "It cannot image bone", "It removes the need for positioning", "It is useful only for soft tissue swelling"],
                    0,
                    "Correct. CT is often more sensitive for subtle elbow lesions because it provides cross-sectional bone detail.",
                ),
                q(
                    "What is a practical disadvantage of CT compared with radiography in orthopaedic cases?",
                    ["It is more expensive and usually requires more advanced equipment", "It cannot assess joints", "It uses no ionising radiation", "It is only available for standing horses"],
                    0,
                    "Correct. CT usually costs more and needs more advanced equipment than plain radiography.",
                ),
            ]
        if "compare the duration of the healing process in cat skin to dog skin" in lower:
            return [
                q(
                    "Why must skin closure and suture planning be considered carefully in cats compared with dogs?",
                    ["Cat skin is relatively delicate and can be more prone to complications if tension is poorly managed", "Cats do not form granulation tissue", "Dogs never require skin sutures", "Cat skin heals by bone deposition"],
                    0,
                    "Correct. Feline skin is comparatively delicate, so tension and closure planning matter.",
                ),
                q(
                    "What should determine timing of skin suture removal after surgery?",
                    ["Species, wound location, tension, and progress of healing", "Only the colour of the suture material", "Exactly the same number of days for every patient", "Whether the patient is male or female"],
                    0,
                    "Correct. Suture removal timing depends on tissue healing and wound factors, not a fixed rule for all patients.",
                ),
            ]
        if lower == "state the information that should be included on a prescription":
            return [
                q(
                    "Which detail must be present on a valid veterinary prescription?",
                    ["Medicine name with dose and administration instructions", "Only the patient's coat colour", "Only the owner's surname", "Only the week of teaching"],
                    0,
                    "Correct. A prescription must clearly identify the medicine and how it is to be used.",
                ),
                q(
                    "Why are patient and prescriber details required on a prescription?",
                    ["To provide legal traceability and safe dispensing", "To reduce drug cost automatically", "To replace medicine records", "To let any animal use the same prescription"],
                    0,
                    "Correct. Prescriptions need traceable patient and prescriber information for safety and legal reasons.",
                ),
            ]
        if "charge for writing a prescription" in lower:
            return [
                q(
                    "Why may veterinary surgeons charge a fee for writing a prescription?",
                    ["Because prescribing involves professional judgement, responsibility, and time", "Because writing a prescription replaces the cost of the medicine", "Because prescriptions can be issued without considering the patient", "Because only controlled drugs require written prescriptions"],
                    0,
                    "Correct. Writing a prescription is a professional service that carries legal and clinical responsibility.",
                ),
                q(
                    "Which statement best explains why prescription writing is not simply an administrative task?",
                    ["The prescriber remains accountable for appropriate medicine choice and instructions", "Any non-clinician can issue it without oversight", "It has no impact on medicine safety", "It removes the need for records"],
                    0,
                    "Correct. Prescribing carries responsibility for appropriate, safe medicine use.",
                ),
            ]
        if "effects of inflammation locally within a joint" in lower or "mediated" in lower and "joint" in lower:
            return [
                q(
                    "Which mediator contributes to pain and vasodilation in an inflamed joint?",
                    ["Prostaglandins", "Insulin", "Thyroxine", "Bile acids"],
                    0,
                    "Correct. Prostaglandins are important mediators of pain and inflammation.",
                ),
                q(
                    "What is a common local effect of synovial inflammation?",
                    ["Increased synovial fluid production and reduced joint comfort", "Immediate ankylosis in every case", "Loss of all periarticular blood supply", "Conversion of cartilage into tendon"],
                    0,
                    "Correct. Inflammation commonly increases effusion and pain in joints.",
                ),
            ]
        if "effusion" in lower and "joint" in lower:
            return [
                q(
                    "What does joint effusion mean?",
                    ["Abnormal accumulation of fluid within the joint cavity", "Mineralisation of the meniscus", "Complete rupture of all periarticular ligaments", "Dislocation of the elbow joint only"],
                    0,
                    "Correct. Effusion is excess fluid in the joint space.",
                ),
                q(
                    "Why does joint effusion develop during inflammation?",
                    ["Increased vascular permeability and synovial fluid production allow more fluid to accumulate", "Because all joints haemorrhage when inflamed", "Because cartilage secretes pus", "Because lymphatics stop existing"],
                    0,
                    "Correct. Inflammatory changes increase fluid entry and reduce normal balance in the joint.",
                ),
            ]
        if "synovial fluid" in lower:
            return [
                q(
                    "How does inflamed synovial fluid commonly differ grossly from normal synovial fluid?",
                    ["It may become more turbid and less viscous", "It becomes more transparent and more ropey in every case", "It is always bright red", "It becomes identical to urine"],
                    0,
                    "Correct. Inflammation often reduces viscosity and increases turbidity.",
                ),
                q(
                    "Which cytological change commonly supports synovial inflammation?",
                    ["Increased nucleated cell count", "Complete absence of cells", "Only mature erythrocytes with no leukocytes", "Presence of hepatocytes"],
                    0,
                    "Correct. Inflamed synovial fluid commonly has increased nucleated cells.",
                ),
            ]
        if "osteophyte" in lower:
            return [
                q(
                    "What is an osteophyte?",
                    ["A bony outgrowth formed at a joint margin", "A fragment of meniscus", "A marrow cavity infection", "A type of growth plate cartilage"],
                    0,
                    "Correct. Osteophytes are bony outgrowths at joint margins.",
                ),
                q(
                    "Why do osteophytes form in chronic joint disease?",
                    ["As part of periarticular remodelling in response to instability or inflammation", "Because articular cartilage ossifies normally in all adults", "Only after septic arthritis", "Because tendons mineralise first"],
                    0,
                    "Correct. Osteophytes reflect chronic joint remodelling in disease.",
                ),
            ]
        if "computed tomography" in lower or " ct " in f" {lower} ":
            return [
                q(
                    "What is a major advantage of CT in elbow disease assessment?",
                    ["Cross-sectional imaging with reduced superimposition of structures", "It uses no ionising radiation", "It always replaces radiography", "It cannot image bone detail"],
                    0,
                    "Correct. CT provides cross-sectional detail and reduces superimposition.",
                ),
                q(
                    "Why are CT safety considerations important?",
                    ["CT uses ionising radiation and requires appropriate protection and justification", "CT is harmless because the patient is sedated", "Only MRI requires radiation safety", "CT safety matters only for contrast studies"],
                    0,
                    "Correct. CT involves ionising radiation and requires proper safety measures.",
                ),
            ]
        if "aseptic technique" in lower:
            return [
                q(
                    "Why is strict aseptic technique important during surgery?",
                    ["To reduce surgical site contamination and infection risk", "To improve radiographic contrast", "To prevent all haemorrhage", "To eliminate the need for analgesia"],
                    0,
                    "Correct. Aseptic technique is central to infection prevention.",
                ),
                q(
                    "Which step supports aseptic surgery?",
                    ["Appropriate patient preparation, sterile instruments, and disciplined theatre protocol", "Touching sterile gloves to non-sterile surfaces freely", "Skipping skin preparation if the wound is small", "Using the same gown between patients"],
                    0,
                    "Correct. Asepsis depends on coordinated sterile preparation and behaviour.",
                ),
            ]
        if "wound will take to heal" in lower or "skin sutures should be removed" in lower:
            return [
                q(
                    "Why do different tissue layers heal at different rates?",
                    ["Tissues differ in vascularity, cellular activity, and structural demands", "All tissues heal at the same rate", "Only skin heals after surgery", "Bone always heals before fascia and skin"],
                    0,
                    "Correct. Healing rate varies by tissue type and blood supply.",
                ),
                q(
                    "When are skin sutures commonly removed from an uncomplicated surgical wound?",
                    ["After sufficient skin healing, often around 10 to 14 days depending on site and patient", "Within 24 hours in all cases", "Only after bone union is complete", "They should never be removed"],
                    0,
                    "Correct. Skin sutures are often removed once the wound has gained adequate superficial strength.",
                ),
            ]
        if "process of growth in bones and cartilage" in lower:
            return [
                q(
                    "Which structure is responsible for longitudinal growth in immature long bones?",
                    ["Physis (growth plate)", "Articular cartilage only", "Periosteum only", "Subchondral bone plate only"],
                    0,
                    "Correct. Longitudinal growth occurs at the growth plate.",
                ),
                q(
                    "What happens during endochondral ossification?",
                    ["Cartilage is progressively replaced by bone", "Fibrous tissue is directly replaced by nerve", "Bone is converted into cartilage", "Tendon becomes mineralised as a normal growth process"],
                    0,
                    "Correct. Endochondral ossification is the process by which cartilage models are replaced by bone.",
                ),
            ]
        if "osteochondritis dissecans" in lower:
            return [
                q(
                    "What is a key pathophysiologic feature of osteochondritis dissecans?",
                    ["Failure of normal endochondral ossification in developing cartilage", "Primary bacterial osteomyelitis of the cortex", "Immune-mediated destruction of tendons", "Loss of ligament blood supply only"],
                    0,
                    "Correct. OCD is associated with disturbed endochondral ossification.",
                ),
                q(
                    "Why can osteochondritis dissecans lead to joint pain and lameness?",
                    ["Abnormal cartilage may fissure or detach and disrupt the joint surface", "It only affects muscle mass", "It prevents red cell production", "It is confined to the skin"],
                    0,
                    "Correct. Cartilage flap formation and joint surface disruption cause pain and dysfunction.",
                ),
            ]

    if title_lower == "clinical reasoning case":
        if "lymphoma" in lower:
            return [
                q(
                    "Which diagnostic test is commonly used to confirm lymphoma in dogs and cats?",
                    ["Cytology or histopathology of affected tissue", "Schirmer tear test", "Faecal flotation", "ACTH stimulation test"],
                    0,
                    "Correct. Cytology or histopathology is commonly used to diagnose lymphoma.",
                ),
                q(
                    "Which finding commonly raises suspicion of lymphoma in a dog or cat?",
                    ["Enlarged peripheral lymph nodes", "Bilateral patellar luxation only", "Distal tail alopecia only", "Chronic claw overgrowth only"],
                    0,
                    "Correct. Peripheral lymphadenomegaly is a common presentation in lymphoma.",
                ),
            ]
        if "pricing decisions" in lower or "pricing fairly for profit" in lower:
            return [
                q(
                    "Which factor commonly influences veterinary service pricing?",
                    ["Costs, perceived value, market context, and business sustainability", "Only the clinician's mood", "Only the weather outside the practice", "Only the breed of the patient"],
                    0,
                    "Correct. Pricing decisions usually reflect cost base, value, and business context.",
                ),
                q(
                    "Why is underpricing a professional and management concern?",
                    ["It can undermine service sustainability and limit reinvestment in care", "It always improves quality of care", "It removes the need for budgeting", "It affects only pharmaceutical wholesalers"],
                    0,
                    "Correct. Unsustainable pricing can compromise the viability of a practice.",
                ),
            ]
        if "hyperadrenocorticism" in lower:
            return [
                q(
                    "Which laboratory abnormality is commonly associated with canine hyperadrenocorticism?",
                    ["Increased alkaline phosphatase activity", "Marked hypoglycaemia", "Severe hyperkalaemia as the classic change", "Profound panleukopenia"],
                    0,
                    "Correct. Increased ALP is a common finding in dogs with hyperadrenocorticism.",
                ),
                q(
                    "Which urine finding is commonly seen in dogs with hyperadrenocorticism?",
                    ["Poor urine concentrating ability", "Consistently extreme glucosuria in every case", "Bilirubinuria only in intact males", "Urinary crystals in every patient"],
                    0,
                    "Correct. Many dogs show PU/PD with relatively dilute urine.",
                ),
            ]
        if "dysuria" in lower or "urethral obstruction" in lower:
            return [
                q(
                    "Which patient with dysuria needs immediate emergency treatment?",
                    ["A cat with urethral obstruction and inability to pass urine", "A dog with a healed skin scar", "A horse with a soft faecal sample", "A rabbit with mild dandruff"],
                    0,
                    "Correct. Urethral obstruction is a true emergency, especially in cats.",
                ),
                q(
                    "Why is urinalysis useful in lower urinary tract disease work-up?",
                    ["It helps assess crystals, infection evidence, and urine characteristics relevant to the case", "It confirms every urolith type on its own", "It replaces imaging in every obstructed patient", "It is performed only after surgery"],
                    0,
                    "Correct. Urinalysis provides useful information for diagnosis and case management.",
                ),
            ]
        if "urolith formation" in lower:
            return [
                q(
                    "What is the key prerequisite for formation of most urinary stones?",
                    ["Supersaturation of urine with stone-forming minerals", "Complete absence of crystals in urine", "Increased lymphatic drainage from the bladder", "Persistent hypoglycaemia"],
                    0,
                    "Correct. Uroliths form when urine becomes supersaturated with relevant minerals.",
                ),
                q(
                    "Which management approach is commonly used to help prevent recurrence of some urolith types?",
                    ["Dietary modification to alter urine composition", "Routine bronchodilator therapy", "Immediate splenectomy", "Avoiding follow-up urinalysis"],
                    0,
                    "Correct. Diet is often used to alter urine chemistry and reduce recurrence risk.",
                ),
            ]
        if "drugs used in the management of lower urinary tract disorders" in lower:
            return [
                q(
                    "Which drug class may be used to reduce urethral spasm in some lower urinary tract cases?",
                    ["Alpha-adrenergic antagonists", "Loop diuretics", "Macrolides", "Anthelmintics"],
                    0,
                    "Correct. Alpha antagonists are used in some cases to reduce urethral tone.",
                ),
                q(
                    "Why must mechanism of action and adverse effects be considered when selecting lower urinary tract drugs?",
                    ["Different drugs target different problems and may carry important adverse effects", "All urinary drugs are interchangeable", "Only purchase price matters", "Mechanism is irrelevant if the patient is blocked"],
                    0,
                    "Correct. Rational drug selection depends on both indication and risk profile.",
                ),
            ]
        if "sinusitis associated with dental disease in equines" in lower:
            return [
                q(
                    "What underlying problem commonly drives sinusitis associated with dental disease in horses?",
                    ["Infection of cheek tooth roots communicating with the sinus", "Primary myocardial degeneration", "Generalised renal failure", "Interdigital dermatitis"],
                    0,
                    "Correct. Apical infection of cheek teeth is a common cause of secondary sinusitis in horses.",
                ),
                q(
                    "Which management option is often important in equine dental sinusitis?",
                    ["Address the diseased tooth as well as sinus drainage and lavage where indicated", "Use thoracocentesis", "Treat only with topical ear medication", "Ignore the dental lesion if discharge is unilateral"],
                    0,
                    "Correct. Successful management often requires treating the dental source as well as the sinus problem.",
                ),
            ]

    if title_lower == "the wobbly dog":
        if "extracranial part of the nervous system" in lower or "spinal cord and the peripheral nervous system" in lower:
            return [
                q(
                    "Which structure is part of the peripheral nervous system rather than the CNS?",
                    ["Peripheral nerve", "Cerebral cortex", "Cerebellum", "Brainstem nucleus"],
                    0,
                    "Correct. Peripheral nerves are part of the PNS.",
                ),
                q(
                    "Which structure belongs to the extracranial nervous system?",
                    ["Spinal nerves", "Thalamus", "Hypothalamus", "Cerebral ventricles"],
                    0,
                    "Correct. Spinal nerves are extracranial components of the nervous system.",
                ),
            ]
        if "gross and microscopic features of the spinal cord" in lower:
            return [
                q(
                    "Where is grey matter located in a spinal cord cross-section?",
                    ["Centrally in a butterfly-shaped pattern", "Only on the outer surface", "Only within the meninges", "Only in the dorsal root ganglion"],
                    0,
                    "Correct. Spinal cord grey matter is central, surrounded by white matter.",
                ),
                q(
                    "What does white matter of the spinal cord primarily contain?",
                    ["Ascending and descending myelinated tracts", "Neuron cell bodies only", "Synovial fluid", "Endocrine acini"],
                    0,
                    "Correct. White matter contains myelinated axonal tracts.",
                ),
            ]
        if "gross and microscopic features of the peripheral nerves" in lower:
            return [
                q(
                    "Which connective tissue layer surrounds individual peripheral nerve fibres?",
                    ["Endoneurium", "Perineurium", "Epineurium", "Periosteum"],
                    0,
                    "Correct. Endoneurium surrounds individual nerve fibres.",
                ),
                q(
                    "Which cell produces myelin in peripheral nerves?",
                    ["Schwann cell", "Oligodendrocyte", "Astrocyte", "Satellite cell"],
                    0,
                    "Correct. Schwann cells myelinate axons in the PNS.",
                ),
            ]
        if "formation of spinal nerves" in lower:
            return [
                q(
                    "A spinal nerve is formed by union of which roots?",
                    ["Dorsal sensory root and ventral motor root", "Left and right dorsal roots only", "Ventral root and sympathetic trunk only", "Dorsal root ganglion and meninges"],
                    0,
                    "Correct. Spinal nerves form from dorsal and ventral roots.",
                ),
                q(
                    "Why are spinal nerves clinically important at the level of intervertebral discs?",
                    ["Disc disease can compress adjacent nerve roots or spinal nerves", "They sit apart from vertebral pathology", "They only carry autonomic fibres", "They bypass the vertebral canal entirely"],
                    0,
                    "Correct. Disc disease can affect nerve roots and spinal nerves near the foramina.",
                ),
            ]
        if "define the term" in lower and "proprioception" in lower:
            return [
                q(
                    "What does proprioception describe?",
                    ["Awareness of body and limb position in space", "Perception of pain intensity only", "Generation of voluntary movement", "Formation of cerebrospinal fluid"],
                    0,
                    "Correct. Proprioception is awareness of body position and movement.",
                ),
                q(
                    "Which clinical test commonly assesses conscious proprioception in a dog?",
                    ["Paw replacement or knuckling response", "Schirmer tear test", "Bile acids test", "Rectal temperature"],
                    0,
                    "Correct. Paw placement testing is commonly used to assess conscious proprioception.",
                ),
            ]
        if "define the term" in lower and "paresis" in lower:
            return [
                q(
                    "What is the correct definition of paresis?",
                    ["Partial loss of voluntary motor function", "Complete absence of nociception", "Normal strength with exaggerated reflexes", "A sensory deficit only"],
                    0,
                    "Correct. Paresis means weakness or incomplete paralysis.",
                ),
                q(
                    "How does paresis differ from plegia?",
                    ["Paresis is weakness, whereas plegia is complete loss of voluntary movement", "Paresis affects only cranial nerves", "Paresis is purely a pain disorder", "There is no difference between the terms"],
                    0,
                    "Correct. Paresis indicates partial motor loss, while plegia indicates complete motor loss.",
                ),
            ]
        if "white and grey matter between the brain and the spinal cord" in lower:
            return [
                q(
                    "How does grey matter distribution differ between cerebrum and spinal cord?",
                    ["Grey matter is superficial in the cerebrum but central in the spinal cord", "Grey matter is central in both", "Grey matter is superficial in both", "Grey matter is absent in the spinal cord"],
                    0,
                    "Correct. Cerebral grey matter is cortical, while spinal grey matter is central.",
                ),
                q(
                    "Where is most white matter located in the cerebral hemisphere?",
                    ["Deep to the cortex", "Within the ventricular system", "Outside the meninges", "Only in the cerebellar nuclei"],
                    0,
                    "Correct. Cerebral white matter lies deep to the cortical grey matter.",
                ),
            ]
        if "somatosensory and viscerosensory receptors" in lower or "baroreceptors" in lower or "nociceptors" in lower:
            return [
                q(
                    "What do nociceptors detect?",
                    ["Potentially damaging stimuli associated with pain", "Blood glucose concentration", "Cardiac valve motion", "Visual light intensity in the retina only"],
                    0,
                    "Correct. Nociceptors detect noxious stimuli.",
                ),
                q(
                    "What is the role of baroreceptors?",
                    ["Detect changes in blood vessel stretch related to blood pressure", "Detect blood oxygen carrying capacity", "Generate voluntary movement", "Produce cerebrospinal fluid"],
                    0,
                    "Correct. Baroreceptors detect pressure-related stretch in vessels.",
                ),
            ]
        if "formation of spinal nerves" in lower:
            return [
                q(
                    "Which fibres travel in the dorsal root of a spinal nerve?",
                    ["Sensory afferent fibres", "Somatic motor efferent fibres only", "Preganglionic sympathetic fibres only", "No functional fibres"],
                    0,
                    "Correct. The dorsal root carries sensory afferent fibres.",
                ),
                q(
                    "Why are spinal nerve roots clinically important near intervertebral discs?",
                    ["Disc protrusion can compress them and cause neurological deficits", "They are protected from all compressive disease", "They only supply autonomic fibres to the gut", "They are separate from vertebral alignment"],
                    0,
                    "Correct. Disc disease can compress roots and affect function.",
                ),
            ]
        if "define the term" in lower and "proprioception" in lower:
            return [
                q(
                    "What does proprioception refer to?",
                    ["Awareness of body and limb position", "Perception of sound frequency", "Detection of blood glucose concentration", "Conscious appreciation of smell only"],
                    0,
                    "Correct. Proprioception is awareness of position and movement of the body.",
                ),
                q(
                    "Loss of proprioception is most likely to affect which function?",
                    ["Normal limb placement and coordination", "Bile secretion", "Cardiac conduction", "Tear production"],
                    0,
                    "Correct. Proprioceptive deficits impair normal limb placement and coordination.",
                ),
            ]
        if "basal ganglia" in lower:
            return [
                q(
                    "What is a major role of the basal ganglia?",
                    ["Modulation and initiation of movement", "Primary formation of CSF", "Direct oxygen exchange", "Generation of spinal reflexes without CNS input"],
                    0,
                    "Correct. Basal ganglia are involved in movement selection and initiation.",
                ),
                q(
                    "Basal ganglia dysfunction would most directly affect which process?",
                    ["Normal initiation and control of voluntary movement", "Urine concentration", "Haematopoiesis", "Middle ear drainage"],
                    0,
                    "Correct. Basal ganglia are involved in movement control.",
                ),
            ]
        if "cortical areas" in lower and "voluntary movement" in lower:
            return [
                q(
                    "Which brain region is most directly involved in initiating voluntary movement?",
                    ["Motor cortex", "Cerebellar cortex only", "Medulla oblongata only", "Pituitary gland"],
                    0,
                    "Correct. Motor cortical areas are central to voluntary movement initiation.",
                ),
                q(
                    "Damage to cortical motor areas would most directly affect what?",
                    ["Planning and execution of voluntary movement", "Primary urine production", "Bile storage", "Synovial fluid formation"],
                    0,
                    "Correct. Motor cortex lesions impair voluntary motor control.",
                ),
            ]
        if "cerebellum in calibrating motor actions" in lower:
            return [
                q(
                    "What is the main role of the cerebellum in movement?",
                    ["Coordination and calibration of motor activity", "Generation of skeletal muscle action potentials at the neuromuscular junction", "Control of erythropoiesis", "Production of spinal nerve roots"],
                    0,
                    "Correct. The cerebellum calibrates and coordinates movement.",
                ),
                q(
                    "Which sign is most consistent with cerebellar dysfunction?",
                    ["Hypermetria", "Flaccid bladder", "Bradyarrhythmia only", "Polyphagia only"],
                    0,
                    "Correct. Hypermetria is a classic sign of cerebellar dysfunction.",
                ),
            ]
        if "upper motor neuron" in lower and "lower motor neuron" in lower:
            return [
                q(
                    "What best defines an upper motor neuron?",
                    ["A neuron whose axon descends from the brain or spinal cord to influence lower motor neurons", "A motor neuron whose cell body lies in peripheral nerve only", "Any sensory neuron entering the spinal cord", "A neuron limited to autonomic ganglia"],
                    0,
                    "Correct. UMNs descend from the CNS to influence LMNs.",
                ),
                q(
                    "Where is the cell body of a lower motor neuron located?",
                    ["In the ventral horn of the spinal cord or in cranial nerve motor nuclei", "In the dorsal root ganglion", "In the cerebellar cortex", "Within the peripheral muscle belly"],
                    0,
                    "Correct. LMN cell bodies lie in the ventral horn or motor cranial nerve nuclei.",
                ),
            ]
        if "gait generation involves interaction" in lower or "upper motor neuron and the lower motor neuron" in lower:
            return [
                q(
                    "Why are both UMN and LMN systems required for normal gait?",
                    ["UMNs modulate and initiate movement while LMNs provide final output to muscle", "LMNs are only sensory pathways", "UMNs directly contract muscle without LMNs", "Gait does not depend on neural control"],
                    0,
                    "Correct. Normal gait requires descending control plus functional final common pathways.",
                ),
                q(
                    "What is the role of the lower motor neuron in gait?",
                    ["Direct activation of skeletal muscle", "Formation of myelin in the CNS", "Production of proprioceptive sensation only", "Control of bile flow"],
                    0,
                    "Correct. LMNs are the final common pathway to muscle.",
                ),
            ]
        if "descending motor pathways" in lower or "motor signals are sent from the brain" in lower:
            return [
                q(
                    "Descending motor tracts carry signals from where to where?",
                    ["From the brain to lower motor neurons in the spinal cord", "From muscles to the cerebral cortex only", "From the kidney to the bladder", "From the heart to the liver"],
                    0,
                    "Correct. Descending tracts convey motor control from brain to spinal motor systems.",
                ),
                q(
                    "What is a major consequence of damage to descending motor tracts?",
                    ["UMN paresis and altered motor control below the lesion", "Primary blindness only", "Loss of all peripheral nerve myelin instantly", "Selective loss of smell only"],
                    0,
                    "Correct. Damage to descending tracts causes UMN signs below the lesion.",
                ),
            ]
        if "define the term" in lower and "paresis" in lower:
            return [
                q(
                    "What does paresis mean clinically?",
                    ["Partial loss of voluntary motor function or weakness", "Complete absence of pain sensation", "Total loss of conscious perception", "Involuntary bladder emptying only"],
                    0,
                    "Correct. Paresis refers to weakness or partial paralysis.",
                ),
                q(
                    "How does paresis differ from paralysis?",
                    ["Paresis is partial weakness, whereas paralysis is complete loss of voluntary movement", "Paresis and paralysis mean exactly the same thing", "Paresis refers only to sensory loss", "Paralysis refers only to pain"],
                    0,
                    "Correct. Paresis is incomplete loss; paralysis is complete loss of movement.",
                ),
            ]
        if "compare the clinical signs" in lower and "upper motor neuron system" in lower:
            return [
                q(
                    "Which sign is more typical of an upper motor neuron lesion than a lower motor neuron lesion?",
                    ["Increased muscle tone", "Markedly reduced reflexes", "Rapid neurogenic muscle atrophy", "Flaccid paralysis as the dominant sign"],
                    0,
                    "Correct. UMN lesions often increase tone and preserve or exaggerate reflexes.",
                ),
                q(
                    "Which sign is more typical of a lower motor neuron lesion?",
                    ["Reduced reflexes and decreased muscle tone", "Spastic gait with increased extensor tone", "Normal muscle mass in chronic disease", "Hypermetric cerebellar ataxia only"],
                    0,
                    "Correct. LMN lesions commonly reduce tone and reflexes.",
                ),
            ]
        if "spinal reflexes are elicited" in lower:
            return [
                q(
                    "What must be intact for a spinal reflex to occur normally?",
                    ["The reflex arc", "Only the contralateral cortex", "Only the cerebellum", "Only the dorsal root ganglion"],
                    0,
                    "Correct. An intact reflex arc is required for a normal spinal reflex.",
                ),
                q(
                    "Why are spinal reflexes useful in neurological examination?",
                    ["They help assess LMN function and lesion localisation", "They measure thyroid function", "They replace gait assessment", "They only assess vision"],
                    0,
                    "Correct. Reflexes help evaluate LMN integrity and localisation.",
                ),
            ]
        if "proprioception is tested" in lower or "postural reactions" in lower:
            return [
                q(
                    "Why are postural reactions tested in neurological examination?",
                    ["To assess proprioceptive pathways and central integration", "To measure primary cardiac output", "To assess only muscle bulk", "To replace cranial nerve examination"],
                    0,
                    "Correct. Postural reactions assess proprioception and integrated motor response.",
                ),
                q(
                    "A postural reaction deficit most directly suggests what?",
                    ["Abnormal proprioceptive pathway function", "Primary liver disease", "Guttural pouch mycosis", "A normal age-related change"],
                    0,
                    "Correct. Postural deficits suggest proprioceptive dysfunction.",
                ),
            ]
        if "bladder and the proximal urethra" in lower:
            return [
                q(
                    "Which somatic nerve is important for the external urethral sphincter?",
                    ["Pudendal nerve", "Vagus nerve", "Femoral nerve", "Radial nerve"],
                    0,
                    "Correct. The pudendal nerve supplies the external urethral sphincter.",
                ),
                q(
                    "Which autonomic system promotes bladder emptying?",
                    ["Parasympathetic system", "Sympathetic system only", "Somatic system only", "Enteric system only"],
                    0,
                    "Correct. Parasympathetic outflow promotes detrusor contraction and voiding.",
                ),
            ]
        if "anal sphincters" in lower or "paralysed dog" in lower:
            return [
                q(
                    "Which nerve is important for external anal sphincter innervation?",
                    ["Pudendal nerve", "Phrenic nerve", "Median nerve", "Oculomotor nerve"],
                    0,
                    "Correct. The external anal sphincter receives somatic innervation via the pudendal nerve.",
                ),
                q(
                    "Why is stakeholder perspective relevant when discussing a paralysed dog?",
                    ["Quality-of-life decisions involve ethical, practical, and welfare considerations for multiple parties", "Only the radiographic findings matter", "Ethics are irrelevant once a diagnosis is made", "Only the clinician's view should be considered"],
                    0,
                    "Correct. Paralysis cases often require multi-stakeholder welfare and ethics discussions.",
                ),
            ]
        if "breed pre-dispositions to intervertebral disc disease" in lower:
            return [
                q(
                    "Which breed type is classically predisposed to Hansen type I intervertebral disc disease?",
                    ["Chondrodystrophic breeds", "Giant sighthounds only", "Arabian horses", "Guinea pigs only"],
                    0,
                    "Correct. Chondrodystrophic breeds are classically predisposed to Hansen type I disc disease.",
                ),
                q(
                    "Why are breed predispositions relevant in disc disease cases?",
                    ["They influence prior probability and differential diagnosis", "They replace neurological examination", "They determine treatment without imaging", "They matter only in cats"],
                    0,
                    "Correct. Breed predisposition helps shape differentials and clinical suspicion.",
                ),
            ]
        if "corticosteroids in animal patients with acute spinal injury" in lower:
            return [
                q(
                    "Why is corticosteroid use in acute spinal injury controversial?",
                    ["Evidence for benefit is limited and adverse effects may be significant", "They are always curative", "They are the only accepted treatment", "They are irrelevant to spinal disease"],
                    0,
                    "Correct. Corticosteroids in acute spinal injury remain controversial because benefits are uncertain and harms exist.",
                ),
                q(
                    "Which principle best reflects evidence-based use of corticosteroids in acute spinal injury?",
                    ["Weigh uncertain benefit against known risks before use", "Use them automatically in every case", "Avoid considering adverse effects", "Base the decision only on owner preference"],
                    0,
                    "Correct. Clinical decisions should balance evidence, risks, and context.",
                ),
            ]
        if "neuropathic pain" in lower or "hyperalgesia" in lower or "allodynia" in lower:
            return [
                q(
                    "What is allodynia?",
                    ["Pain produced by a stimulus that is not normally painful", "Complete absence of pain perception", "Pain only during exercise", "Inflammation of a dorsal root ganglion"],
                    0,
                    "Correct. Allodynia is pain in response to a normally non-painful stimulus.",
                ),
                q(
                    "What is hyperalgesia?",
                    ["An exaggerated pain response to a normally painful stimulus", "Loss of proprioception", "Weakness without pain", "Absence of nociceptor activity"],
                    0,
                    "Correct. Hyperalgesia is increased pain response to a noxious stimulus.",
                ),
            ]
        if "acute pain may be quantified" in lower:
            return [
                q(
                    "Why are pain scoring tools used in animals?",
                    ["To structure pain assessment and guide analgesic decisions", "To replace clinical observation", "To diagnose every orthopaedic disorder", "To estimate blood pressure"],
                    0,
                    "Correct. Pain tools help standardise assessment and treatment decisions.",
                ),
                q(
                    "Which feature is commonly included in acute pain scoring?",
                    ["Behavioural and posture changes", "Only hair colour", "Only respiratory disease history", "Only serum albumin"],
                    0,
                    "Correct. Pain scoring commonly uses behavioural and posture-related indicators.",
                ),
            ]

    if title_lower == "bovine distal limb":
        if "anatomical terminology" in lower:
            return [
                q(
                    "Relative to the fetlock, which term correctly describes a structure closer to the hoof?",
                    ["Distal", "Proximal", "Axial", "Palmar"],
                    0,
                    "Correct. Distal means farther from the trunk and closer to the hoof.",
                ),
                q(
                    "In a bovine digit, what does the term axial refer to?",
                    ["The side facing the interdigital space", "The side facing away from the other claw", "The dorsal surface only", "The proximal phalanx only"],
                    0,
                    "Correct. Axial refers to the side facing the axis between the digits.",
                ),
            ]
        if "ligaments and tendons" in lower:
            return [
                q(
                    "Which structure is a tendon rather than a ligament in the bovine distal limb?",
                    ["Deep digital flexor tendon", "Collateral ligament of the distal interphalangeal joint", "Interdigital ligament", "Suspensory ligament of the udder"],
                    0,
                    "Correct. The deep digital flexor tendon is one of the major distal limb tendons.",
                ),
                q(
                    "What is the main mechanical role of digital flexor tendons in the bovine distal limb?",
                    ["To flex distal joints and support weight-bearing mechanics", "To produce synovial fluid", "To innervate the hoof", "To generate erythrocytes"],
                    0,
                    "Correct. Digital flexor tendons contribute to joint flexion and distal limb support.",
                ),
            ]
        if "vessels and nerves" in lower:
            return [
                q(
                    "Why is distal venous anatomy clinically important in cattle?",
                    ["It supports procedures such as intravenous regional anaesthesia", "It only matters for thoracic surgery", "It has no role in lameness management", "It is relevant only to horn amputation"],
                    0,
                    "Correct. Distal veins are important landmarks for IVRA and surgery.",
                ),
                q(
                    "What is a likely consequence of damaging distal digital nerves during surgery or severe foot disease?",
                    ["Altered or lost sensation in the affected digit", "Immediate renal failure", "Loss of rumen motility", "Development of a cardiac murmur"],
                    0,
                    "Correct. Distal digital nerves are important for sensation in the foot.",
                ),
            ]
        if "hoof and corium" in lower or "foot trimming" in lower:
            return [
                q(
                    "Which structure is part of the bovine corium rather than the bony skeleton?",
                    ["Sole corium", "Distal phalanx", "Middle phalanx", "Proximal sesamoid bone"],
                    0,
                    "Correct. The sole corium is a soft tissue structure involved in horn production.",
                ),
                q(
                    "Why is hoof and corium anatomy important in routine foot trimming?",
                    ["To remove excess horn while protecting sensitive living tissue", "To maximise exposure of the corium", "To avoid balanced weight bearing", "To eliminate the digital cushion"],
                    0,
                    "Correct. Trimming must preserve normal function and avoid damaging sensitive tissue.",
                ),
            ]
        if "ivra" in lower or "digit amputation" in lower:
            return [
                q(
                    "What is the purpose of intravenous regional anaesthesia in the bovine distal limb?",
                    ["To provide local anaesthesia to distal tissues below a tourniquet", "To produce general anaesthesia", "To improve milk let-down", "To treat systemic shock"],
                    0,
                    "Correct. IVRA provides regional desensitisation distal to the tourniquet.",
                ),
                q(
                    "Why is identification of distal veins and major soft tissue structures important before digit amputation?",
                    ["It supports effective anaesthesia and safer surgical planning", "It only matters for reproductive surgery", "It eliminates the need for restraint", "It is irrelevant once a bandage is applied"],
                    0,
                    "Correct. Accurate vascular knowledge is important for these procedures.",
                ),
            ]

    if title_lower == "drugs and the law":
        if "reasons for regulation" in lower:
            return [
                q(
                    "Why are veterinary medicines regulated?",
                    ["To protect animal welfare, public safety, and medicine quality", "Only to increase administrative burden", "To prevent all off-label use in every situation", "Only to reduce competition between practices"],
                    0,
                    "Correct. Regulation protects patients, users, consumers, and medicine standards.",
                ),
                q(
                    "Which concern is especially relevant to regulation of medicines in food animals?",
                    ["Residues in the food chain", "Fur colour variation", "Hoof conformation", "Show-ring performance"],
                    0,
                    "Correct. Food safety is a major reason medicines are regulated in food-producing species.",
                ),
            ]
        if "distribution categories" in lower or "sqp" in lower or "controlled drugs" in lower or "storage and disposal" in lower or "suspect adverse event" in lower:
            return [
                q(
                    "What does a medicine's distribution category determine?",
                    ["Who may prescribe, supply, or administer it", "Its chemical structure", "Its route of renal excretion only", "Its colour on the shelf"],
                    0,
                    "Correct. Distribution categories define how medicines may legally be supplied and used.",
                ),
                q(
                    "Why must suspected adverse reactions to medicines be reported?",
                    ["To support pharmacovigilance and medicine safety monitoring", "To avoid keeping clinical records", "To transfer liability automatically to manufacturers", "To replace all follow-up care"],
                    0,
                    "Correct. Reporting supports ongoing surveillance of medicine safety.",
                ),
            ]
        if "suitably qualified person" in lower or "(sqp)" in lower:
            return [
                q(
                    "What does SQP stand for in veterinary medicines regulation?",
                    ["Suitably Qualified Person", "Standard Quality Procedure", "Safe Quarantine Permit", "Surgical Quality Plan"],
                    0,
                    "Correct. SQP stands for Suitably Qualified Person.",
                ),
                q(
                    "Why is the SQP role important legally?",
                    ["SQPs are authorised to supply certain categories of veterinary medicines within defined rules", "SQPs can perform any act of veterinary surgery", "SQPs replace veterinary surgeons in all prescribing", "SQPs exist only for human medicines"],
                    0,
                    "Correct. SQPs are relevant to lawful supply of certain veterinary medicines.",
                ),
            ]

    if title_lower == "clinical pathology: approach to the pupd patient - part a" or title_lower == "clinical pathology: approach to the pupd patient - part b" or title_lower == "clinical pathology : applied discussion session":
        if "energy metabolism" in lower:
            return [
                q(
                    "Which biochemical abnormality is classically associated with diabetes mellitus?",
                    ["Hyperglycaemia", "Severe hypocalcaemia only", "Marked hypernatraemia only", "Low urea with no other changes"],
                    0,
                    "Correct. Hyperglycaemia is a key biochemical abnormality in diabetes mellitus.",
                ),
                q(
                    "Why is interpretation of glucose and ketone-related changes important in energy metabolism disorders?",
                    ["They help identify disorders such as diabetes mellitus and ketoacidosis", "They sit outside endocrine disease", "They only matter in horses", "They replace urinalysis completely"],
                    0,
                    "Correct. These data help identify major metabolic disorders.",
                ),
            ]
        if "electrolyte" in lower or "na+" in lower or "po43-" in lower or "ca2+" in lower:
            return [
                q(
                    "Which electrolyte pattern raises suspicion of hypoadrenocorticism in a PUPD work-up?",
                    ["Hyponatraemia with hyperkalaemia", "Hypernatraemia with hypokalaemia", "Hypocalcaemia with hyperphosphataemia only", "Hyperchloraemia with normal sodium and potassium only"],
                    0,
                    "Correct. Hyponatraemia with hyperkalaemia is a classic clue for hypoadrenocorticism.",
                ),
                q(
                    "Why is urine specific gravity important when investigating PUPD?",
                    ["It helps determine whether the kidneys are appropriately concentrating urine", "It diagnoses pancreatitis directly", "It replaces serum biochemistry", "It only matters in dehydration scoring"],
                    0,
                    "Correct. Urine concentrating ability is central to PUPD assessment.",
                ),
            ]
        if "pancreas" in lower or "liver" in lower or "gastrointestinal tract" in lower or "muscles" in lower or "kidneys" in lower:
            return [
                q(
                    "Which blood analyte is commonly used when assessing hepatobiliary involvement in a biochemical profile?",
                    ["Bilirubin", "Troponin only", "Creatine kinase only", "Packed cell volume only"],
                    0,
                    "Correct. Bilirubin is a commonly interpreted analyte in hepatobiliary assessment.",
                ),
                q(
                    "Which change would support azotaemia related to renal pathology?",
                    ["Increased urea and creatinine", "Decreased total protein only", "Isolated high ALP only", "Isolated low sodium only"],
                    0,
                    "Correct. Raised urea and creatinine support azotaemia.",
                ),
            ]
        return [
            q(
                "Which biochemical abnormality can be relevant in a PUPD investigation?",
                ["Changes in glucose, urea, creatinine, electrolytes, or calcium depending on the cause", "Only haircoat colour changes", "Only platelet clumping", "Only faecal flotation results"],
                0,
                "Correct. PUPD interpretation depends on integrating several biochemical abnormalities.",
            ),
            q(
                "Why is integration of biochemistry and urinalysis important in PUPD cases?",
                ["Together they help build differentials and guide the next diagnostic tests", "Either one completely replaces the other", "They are useful only after biopsy", "They do not by themselves exclude endocrine or renal disease"],
                0,
                "Correct. Integrated interpretation is central to a PUPD work-up.",
            ),
        ]

    if title_lower == "growth and development in farm animals":
        if "isometric and allometric growth" in lower:
            return [
                q(
                    "What best describes allometric growth?",
                    ["Different body parts growing at different relative rates", "All tissues growing at exactly the same rate", "Growth occurring only after sexual maturity", "Growth limited to adipose tissue"],
                    0,
                    "Correct. Allometric growth means body components grow at different relative rates.",
                ),
                q(
                    "What best describes isometric growth?",
                    ["Different parts growing at the same relative rate", "Only muscle growing faster than bone", "Growth restricted to early embryonic life", "Only adipose tissue deposition after puberty"],
                    0,
                    "Correct. Isometric growth means parts grow at similar relative rates.",
                ),
            ]
        if "biological variables controlling growth" in lower:
            return [
                q(
                    "Which factor is a major biological regulator of growth?",
                    ["Hormonal control including growth hormone and IGF pathways", "Coat colour only", "Ear tag number", "Water trough shape"],
                    0,
                    "Correct. Endocrine control is central to growth regulation.",
                ),
                q(
                    "Why does nutrition influence growth biology?",
                    ["Growth depends on energy and nutrient supply for tissue deposition", "Nutrition only affects hair length", "Growth is fully predetermined and unaffected by feeding", "Nutrition matters only after maturity"],
                    0,
                    "Correct. Adequate nutrition is essential for normal growth and body composition.",
                ),
            ]
        if "onset of puberty" in lower or "early and late maturity" in lower or "body composition" in lower:
            return [
                q(
                    "What is meant by early maturity in growth terms?",
                    ["Reaching a more advanced stage of body composition at a younger age", "Delayed puberty in all animals", "Permanent failure to deposit fat", "Absence of skeletal growth"],
                    0,
                    "Correct. Early maturing animals reach compositional maturity sooner.",
                ),
                q(
                    "Which factor can alter body composition during growth?",
                    ["Diet composition and sex", "Hoof trimming frequency only", "Barn paint colour", "Ear position at rest"],
                    0,
                    "Correct. Diet and sex both influence body composition.",
                ),
            ]
        if "feed intake and fatness" in lower or "chemical growth promotion" in lower:
            return [
                q(
                    "How does greater energy intake commonly affect body composition?",
                    ["It can increase fat deposition if intake exceeds growth needs", "It prevents any fat deposition", "It only changes bone mineral density", "It has no effect on carcass composition"],
                    0,
                    "Correct. Excess energy intake can increase fatness.",
                ),
                q(
                    "Why are growth promotants discussed in relation to body composition?",
                    ["They can alter rates of lean and fat tissue deposition", "They only affect hoof horn", "They make nutrition irrelevant", "They have no effect on growth outcomes"],
                    0,
                    "Correct. Growth-promoting interventions can change tissue deposition patterns.",
                ),
            ]
        if "extreme growth or conformation" in lower:
            return [
                q(
                    "What can be a consequence of selecting for extreme growth or conformation?",
                    ["Increased risk of health or welfare problems", "Guaranteed improvement in all functional traits", "Complete removal of dystocia risk", "Elimination of orthopaedic disease"],
                    0,
                    "Correct. Extreme growth or conformation can create health and welfare problems.",
                ),
                q(
                    "Why must conformation extremes be considered critically in livestock production?",
                ["Because production traits can be accompanied by unintended welfare costs", "Because conformation has no link to function", "Because only coat pattern matters commercially", "Because growth rate is separate from structure"],
                    0,
                    "Correct. Selection for production traits can create structural and welfare tradeoffs.",
                ),
            ]
        return [
            q(
                "Which factor commonly affects growth and body composition in farm animals?",
                ["Sex, nutrition, and endocrine control", "Only coat colour", "Only hoof shape", "Only barn temperature"],
                0,
                "Correct. Growth is influenced by multiple biological and management factors.",
            ),
            q(
                "Why is understanding growth biology important in livestock systems?",
                ["It helps interpret production efficiency, carcass composition, and welfare outcomes", "It is irrelevant outside embryology", "It only matters for companion animals", "It removes the need for feeding management"],
                0,
                "Correct. Growth knowledge is important for production and welfare decisions.",
            ),
        ]

    if title_lower == "meat cuts":
        return [
            q(
                "Why is knowledge of major meat cuts relevant to veterinary public health work?",
                ["It helps relate post-mortem findings and lesions to anatomical regions of carcasses", "It only matters for culinary presentation", "It replaces carcass inspection", "It is irrelevant once the animal is slaughtered"],
                0,
                "Correct. Anatomical knowledge supports inspection and lesion interpretation.",
            ),
            q(
                "Why can intramuscular injections affect meat quality?",
                ["They may create lesions or trimming losses in economically important muscles", "They improve tenderness in all cases", "They prevent all carcass bruising", "They eliminate the need for withdrawal periods"],
                0,
                "Correct. Injection-site damage can reduce quality and lead to wastage.",
            ),
        ]

    if title_lower == "food animal public health":
        return [
            q(
                "Which stage is part of the pre-harvest phase in food animal public health?",
                ["On-farm production and transport before slaughter", "Retail cooking by consumers", "Restaurant menu design", "Domestic freezer maintenance only"],
                0,
                "Correct. Pre-harvest covers the stages before slaughter, including farm and transport factors.",
            ),
            q(
                "Why is pathogen control before slaughter important?",
                ["It reduces the risk of foodborne infection entering the food chain later", "It only affects cosmetic carcass appearance", "It removes the need for slaughter hygiene", "It is relevant only to companion animals"],
                0,
                "Correct. Pre-harvest control helps reduce downstream food safety risk.",
            ),
        ]

    if title_lower == "overview of abattoir processes" or title_lower == "abattoir layout and operation":
        return [
            q(
                "Why does abattoir layout matter for food hygiene?",
                ["It helps separate dirty and clean processes to reduce contamination", "It only affects building aesthetics", "It sits outside product hygiene", "It prevents all need for legislation"],
                0,
                "Correct. Good layout reduces cross-contamination risk.",
            ),
            q(
                "Why is potable water important in abattoir operation?",
                ["It is needed for hygienic processing and cleaning", "It is only used for cooling machinery", "It replaces carcass inspection", "It has no role in food safety"],
                0,
                "Correct. Clean water is essential for hygienic slaughter and processing.",
            ),
        ]

    if title_lower == "professionalism: health and safety 3":
        return [
            q(
                "Which body has a major role in health and safety enforcement in the UK?",
                ["Health and Safety Executive", "Kennel Club", "British Horse Society", "Royal Agricultural Society"],
                0,
                "Correct. The HSE is a key UK health and safety regulator.",
            ),
            q(
                "Why should incidents be appraised from a health and safety perspective?",
                ["To identify causes and reduce the risk of recurrence", "Only to allocate blame", "To avoid reporting requirements", "Because near-misses do not matter"],
                0,
                "Correct. Incident review supports prevention and safer systems of work.",
            ),
        ]

    if title_lower == "cardiology 3: acquired cardiac disease pathology 2" or title_lower == "cardiology 4: treatment of heart disease" or title_lower == "cardiology 8: congenital cardiac disease" or title_lower == "cardiology: small animal cardiology case seminar" or title_lower == "equine cardiology 1" or title_lower == "equine cardiology 2":
        if "heart failure" in lower:
            return [
                q(
                    "What is congestive heart failure?",
                    ["Failure of the heart leading to fluid accumulation because output and filling pressures are inadequate or maladaptive", "Any heart murmur with no haemodynamic consequence", "A disease confined to the kidneys", "A normal consequence of ageing in all animals"],
                    0,
                    "Correct. Congestive heart failure involves cardiac dysfunction with pathologic fluid accumulation.",
                ),
                q(
                    "Which finding is more typical of left-sided than right-sided heart failure?",
                    ["Pulmonary oedema", "Ascites as the primary sign", "Jugular distension only", "Dependent subcutaneous oedema only"],
                    0,
                    "Correct. Left-sided failure commonly leads to pulmonary oedema.",
                ),
            ]
        if "diuretic" in lower or "treat heart failure" in lower or "drugs commonly used" in lower:
            return [
                q(
                    "Which drug is commonly used as a first-line diuretic in canine congestive heart failure?",
                    ["Furosemide", "Methimazole", "Insulin", "Atropine"],
                    0,
                    "Correct. Furosemide is commonly used for diuresis in CHF.",
                ),
                q(
                    "Why are diuretics useful in congestive heart failure?",
                    ["They reduce fluid accumulation associated with congestion", "They cure the primary valve lesion", "They increase afterload to improve output", "They replace all other cardiac therapies"],
                    0,
                    "Correct. Diuretics are used to manage congestion and oedema.",
                ),
            ]
        if "arrhythmia" in lower or "murmur" in lower or "diagnostic techniques" in lower or "congenital cardiac disease" in lower:
            return [
                q(
                    "Which test is most useful for evaluating cardiac rhythm disturbances?",
                    ["Electrocardiography", "Faecal culture", "Skin biopsy", "Otoscopy"],
                    0,
                    "Correct. ECG is the primary test for rhythm evaluation.",
                ),
                q(
                    "Which test is especially useful for assessing congenital structural cardiac disease?",
                    ["Echocardiography", "Abdominal radiography", "Urine dipstick", "Fine-needle aspirate of lymph node"],
                    0,
                    "Correct. Echocardiography is central to structural cardiac assessment.",
                ),
            ]
        if "pathological findings associated with (i) left sided heart failure" in lower or "right sided heart failure" in lower:
            return [
                q(
                    "Which lesion is classically associated with left-sided heart failure?",
                    ["Pulmonary oedema", "Ascites as the main lesion", "Hepatic nutmeg change as the only major finding", "Diffuse splenic torsion"],
                    0,
                    "Correct. Left-sided heart failure commonly causes pulmonary oedema.",
                ),
                q(
                    "Which lesion is more typical of right-sided heart failure?",
                    ["Ascites", "Pulmonary oedema as the sole hallmark", "Middle ear effusion", "Renal cortical necrosis"],
                    0,
                    "Correct. Right-sided heart failure commonly leads to systemic venous congestion and ascites.",
                ),
            ]
        if "different diseases of the heart may lead to heart failure" in lower:
            return [
                q(
                    "How can chronic valve disease lead to heart failure?",
                    ["By causing volume overload and progressive cardiac remodelling", "By preventing any chamber enlargement", "By eliminating neurohormonal activation", "By directly causing laminitis"],
                    0,
                    "Correct. Valve disease can drive volume overload, remodelling, and eventual failure.",
                ),
                q(
                    "Why can cardiomyopathy lead to congestive heart failure?",
                    ["It impairs effective cardiac pumping or filling", "It only affects skeletal muscle", "It has no haemodynamic effect", "It always resolves without treatment"],
                    0,
                    "Correct. Cardiomyopathy can impair cardiac performance enough to cause failure.",
                ),
            ]

    if title_lower == "functional neuroanatomy and the neurological examination":
        if "describe the steps of a neurological examination" in lower:
            return [
                q(
                    "Which component is part of a standard neurological examination?",
                    ["Assessment of mental status, gait, postural reactions, cranial nerves, and spinal reflexes", "Thoracic radiography only", "Milk culture", "Abdominal surgery preparation"],
                    0,
                    "Correct. A neurological exam includes these major components.",
                ),
                q(
                    "Why is gait assessment often performed early in the neurological examination?",
                    ["It provides immediate information about coordination, weakness, and lesion localisation", "It replaces cranial nerve assessment", "It is only useful in spinal trauma", "It is done only after sedation"],
                    0,
                    "Correct. Observation of gait yields high-value localisation information early in the exam.",
                ),
            ]

    if title_lower == "the squinting guinea pig":
        return [
            q(
                "Which embryonic structure gives rise to the optic cup during eye development?",
                ["Neuroectoderm of the forebrain", "Paraxial mesoderm", "Endoderm of the gut tube", "Intermediate mesoderm only"],
                0,
                "Correct. The optic cup develops from neuroectoderm associated with the forebrain.",
            ),
            q(
                "Why is ocular embryology clinically relevant?",
                ["Congenital eye defects can often be understood by recognising failures in normal development", "It only matters in fish", "It has no relation to congenital disease", "It replaces ocular examination"],
                0,
                "Correct. Developmental eye abnormalities are best understood in embryologic context.",
            ),
        ]

    if title_lower == "veterinary medicine and disease surveillance 1":
        return [
            q(
                "Why is veterinary involvement important in disease surveillance?",
                ["Veterinarians contribute to detection, reporting, control, and interpretation of animal and foodborne disease risks", "Surveillance is carried out only by farmers", "Veterinarians are not involved in foodborne disease issues", "Surveillance matters only after international outbreaks"],
                0,
                "Correct. Veterinary roles are central in surveillance and disease control systems.",
            ),
            q(
                "What is a major purpose of disease surveillance?",
                ["Early detection of disease trends and emerging threats", "Replacement of all diagnostic testing", "Reducing the need for reporting", "Limiting investigation to companion animals only"],
                0,
                "Correct. Surveillance supports early detection and response to disease threats.",
            ),
        ]

    if title_lower == "notifiable diseases: scrapie / bse":
        return [
            q(
                "Why are control measures for scrapie and BSE important for food production?",
                ["They protect animal health, food safety, and public confidence", "They only affect show animal movement", "They sit outside sustainability", "They matter only to laboratory researchers"],
                0,
                "Correct. TSE controls matter for food safety, trade, and confidence in production systems.",
            ),
            q(
                "Which measure has been central to BSE control?",
                ["Restrictions on ruminant-derived protein in feed", "Routine use of broad-spectrum antibiotics", "Mandatory CT scanning of all cattle", "Universal castration of calves"],
                0,
                "Correct. Feed controls were central to controlling BSE.",
            ),
        ]

    if title_lower == "food safety and public health: bees and honey":
        return [
            q(
                "Why is honey relevant to zoonotic and food safety discussion?",
                ["It can carry microbiological hazards of public health importance", "It is always sterile in every circumstance", "It has no relevance to surveillance", "It is regulated only as a cosmetic product"],
                0,
                "Correct. Honey can carry hazards relevant to food safety and surveillance.",
            ),
            q(
                "Why is surveillance of honey products important?",
                ["It helps identify hazards and monitor product safety", "It only measures taste preference", "It removes the need for hygiene in production", "It sits within wider public health concerns"],
                0,
                "Correct. Surveillance supports public health and food safety monitoring.",
            ),
        ]

    if title_lower == "mobility matters":
        return [
            q(
                "Why must data sources on cattle lameness be appraised critically?",
                ["Different recording systems vary in bias, completeness, and reliability", "All lameness datasets are equally reliable", "Only gait score data can be used in research", "Reliability is irrelevant if sample size is large"],
                0,
                "Correct. Data quality affects the validity of conclusions about lameness.",
            ),
            q(
                "Why do multiple outcome variables increase the risk of misleading p-values?",
                ["Multiple testing increases the chance of false-positive findings", "It guarantees all results are significant", "It removes the need for confidence intervals", "It only affects descriptive studies"],
                0,
                "Correct. Multiple comparisons increase the risk of type I error.",
            ),
        ]

    if title_lower == "equine distal limb":
        return [
            q(
                "Why are palmar digital nerves clinically important in the equine distal limb?",
                ["They are commonly targeted in diagnostic nerve blocks", "They supply the diaphragm", "They only innervate the ear", "They are irrelevant to lameness work-ups"],
                0,
                "Correct. Palmar digital nerves are important targets in distal limb lameness localisation.",
            ),
            q(
                "Which anatomical structures are key support structures of the equine distal limb?",
                ["Flexor tendons and suspensory apparatus", "Pancreas and spleen", "Intercostal muscles", "Mandibular salivary glands"],
                0,
                "Correct. Tendons and suspensory structures are central to distal limb function and injury.",
            ),
        ]

    if title_lower == "production animal therapeutics":
        if "responsible, sustainable and safe medicine use" in lower:
            return [
                q(
                    "Which prescribing approach best reflects responsible medicine use in food-producing animals?",
                    ["Use the right drug only when indicated, with correct dose, duration, and withdrawal advice", "Use broad-spectrum antimicrobials by default in every case", "Treat the whole herd without diagnosis whenever possible", "Ignore medicine records if the clinical response is good"],
                    0,
                    "Correct. Responsible medicine use requires clear indication, correct dosing, and stewardship.",
                ),
                q(
                    "Why is sustainable medicine use especially important in food animal practice?",
                    ["It helps protect efficacy, food safety, and public confidence", "It removes the need for diagnostics", "It matters only in companion animals", "It allows zero record keeping"],
                    0,
                    "Correct. Stewardship in food animals matters for resistance control, residues, and public health.",
                ),
            ]
        if "components of a prescription" in lower:
            return [
                q(
                    "Which item must appear on a prescription for food-producing animals?",
                    ["Withdrawal period where relevant", "Only the animal's nickname", "Radiographic findings", "The week of teaching"],
                    0,
                    "Correct. Food animal prescriptions must account for withdrawal periods to protect the food chain.",
                ),
                q(
                    "Why do medicated feed prescriptions require particular care?",
                    ["They must clearly specify lawful medicine use so dosing and compliance are maintained", "Feedstuffs are exempt from prescription rules", "They are used only in non-food species", "They do not need animal identification"],
                    0,
                    "Correct. Medicated feed still requires precise, lawful prescribing.",
                ),
            ]
        if "record keeping" in lower or "adverse reactions" in lower:
            return [
                q(
                    "Why is medicine record keeping important in food-producing animals?",
                    ["It supports traceability, legal compliance, and residue control", "It is optional if the farmer remembers treatment", "It is required only for vaccines", "It replaces the need for withdrawal periods"],
                    0,
                    "Correct. Medicine records are essential for traceability and food safety.",
                ),
                q(
                    "What should be done if a suspected adverse reaction to a veterinary medicine occurs?",
                    ["Record it and report it through the appropriate pharmacovigilance system", "Ignore it if the animal recovers", "Repeat the same treatment in more animals first", "Delete all treatment records"],
                    0,
                    "Correct. Suspected adverse reactions should be recorded and reported appropriately.",
                ),
            ]
        return [
            q(
                "What does the RCVS 'Under Care' concept relate to?",
                ["The professional basis required before prescribing or directing treatment", "The legal definition of carcass condemnation", "The classification of anaesthetic depth", "The pathology of pulmonary oedema"],
                0,
                "Correct. 'Under Care' defines the professional relationship needed for prescribing decisions.",
            ),
            q(
                "Why is 'Under Care' important in production animal therapeutics?",
                ["It underpins responsible prescribing and accountability", "It only applies to companion animals", "It removes the need for record keeping", "It is separate from medicine supply decisions"],
                0,
                "Correct. Therapeutic decisions depend on appropriate professional oversight.",
            ),
        ]

    if title_lower == "equine clinical examination":
        return [
            q(
                "Why is examining the third eyelid and conjunctiva useful in the horse?",
                ["It contributes to assessment of mucous membrane colour and ocular health", "It determines the exact cardiac rhythm", "It replaces thoracic auscultation", "It only matters during anaesthesia"],
                0,
                "Correct. Ocular and conjunctival examination contributes to general clinical assessment.",
            ),
            q(
                "Why is auscultation of the equine abdomen included in routine examination?",
                ["It helps assess gut sounds and gastrointestinal activity", "It directly measures serum potassium", "It diagnoses all colic causes immediately", "It is only done in foals"],
                0,
                "Correct. Abdominal auscultation is part of general clinical assessment in horses.",
            ),
        ]

    if title_lower == "calculations":
        return [
            q(
                "What is needed to calculate a drug dose accurately?",
                ["Patient weight and the dose rate in mg/kg", "Only the content type of the session", "Only the drug bottle colour", "The owner's postcode"],
                0,
                "Correct. Weight and dose rate are fundamental to dose calculation.",
            ),
            q(
                "Why do non-rebreathing systems require higher fresh gas flow than circle systems?",
                ["They rely on higher flow to prevent rebreathing of carbon dioxide", "They have a CO2 absorber in routine use", "They are only used in ruminants", "They provide automatic ventilation without oxygen"],
                0,
                "Correct. Non-rebreathing systems need higher flow to clear exhaled gas.",
            ),
        ]

    if title_lower == "the poorly kitten":
        return [
            q(
                "Which coronavirus-associated disease is the severe immune-mediated condition of cats?",
                ["Feline infectious peritonitis", "Feline asthma", "Feline hyperthyroidism", "Feline diabetes mellitus"],
                0,
                "Correct. FIP is the severe disease associated with pathogenic FCoV infection.",
            ),
            q(
                "Which management principle helps reduce FCoV transmission in multi-cat settings?",
                ["Good hygiene and reduction of faecal-oral spread", "Sharing litter trays between all groups", "Increasing stocking density", "Avoiding cleaning of food bowls"],
                0,
                "Correct. FCoV spreads largely by the faecal-oral route, so hygiene matters.",
            ),
        ]

    if title_lower == "bovine udder health 2" or title_lower == "bovine udder health case seminar":
        return [
            q(
                "How is contagious mastitis commonly spread within a herd?",
                ["During milking between infected and uninfected cows", "Primarily by hoof trimming equipment", "Only through transplacental transmission", "Exclusively by aerosol spread in pasture"],
                0,
                "Correct. Contagious mastitis pathogens commonly spread during milking.",
            ),
            q(
                "Why does parlour function matter in mastitis control?",
                ["Milking machine performance influences teat-end health and transmission risk", "It only affects milk temperature", "It is irrelevant if antibiotics are used", "It matters only for dry cows"],
                0,
                "Correct. Parlour function and milking routine are important in mastitis control.",
            ),
        ]

    if title_lower == "equine oncology":
        return [
            q(
                "Which is a common external tumour of the horse?",
                ["Sarcoid", "Insulinoma", "Mast cell leukaemia", "Perianal adenoma"],
                0,
                "Correct. Sarcoids are among the most common equine tumours.",
            ),
            q(
                "Why might a horse with a tumour be referred?",
                ["Complex treatment planning, difficult tumour location, or need for specialist options", "Tumours never require referral", "Only because the owner requests a vaccination", "Because prognosis is always hopeless"],
                0,
                "Correct. Referral may be appropriate for complex or specialised tumour management.",
            ),
        ]

    if title_lower == "urinary pathology case seminar":
        return [
            q(
                "Why is correlation between gross and microscopic urinary lesions useful?",
                ["It helps refine differentials and reach a more defensible final diagnosis", "It only matters in endocrine disease", "It replaces clinical history", "It is irrelevant if the kidneys are enlarged"],
                0,
                "Correct. Integrating gross and microscopic findings improves pathologic diagnosis.",
            ),
            q(
                "Which organ belongs to the urinary system in pathology assessment?",
                ["Kidney", "Gallbladder", "Pancreas", "Adrenal medulla only"],
                0,
                "Correct. Kidneys are central organs of the urinary system.",
            ),
        ]

    if title_lower == "overview of the lymphatic system":
        if "organs involved in the lymphatic system" in lower or "formation of lymph" in lower or "hydrostatic and colloid osmotic pressures" in lower:
            return [
                q(
                    "Which structure is an organ of the lymphatic system?",
                    ["Lymph node", "Adrenal gland", "Thyroid gland", "Mitral valve"],
                    0,
                    "Correct. Lymph nodes are major lymphatic organs.",
                ),
                q(
                    "What drives movement of fluid out of capillaries and contributes to lymph formation?",
                    ["Capillary hydrostatic pressure exceeding plasma colloid osmotic pressure", "Plasma colloid osmotic pressure exceeding hydrostatic pressure", "Complete lymphatic obstruction", "Reduced arterial perfusion to zero"],
                    0,
                    "Correct. Outward filtration occurs when hydrostatic pressure exceeds opposing oncotic pressure.",
                ),
            ]
        if "gross anatomy and function of the lymphatics" in lower:
            return [
                q(
                    "What is one major function of the lymphatic system?",
                    ["Return tissue fluid to the circulation and support immune surveillance", "Produce bile pigments", "Generate cardiac action potentials", "Concentrate urine"],
                    0,
                    "Correct. The lymphatic system supports drainage and immune function.",
                ),
                q(
                    "Why are lymph nodes important in oncology?",
                    ["They are common sites of metastatic spread and immune interaction", "They prevent all tumour dissemination", "They sit outside cancer staging", "They only exist in the gastrointestinal tract"],
                    0,
                    "Correct. Lymph nodes are important in tumour spread and staging.",
                ),
            ]

    if title_lower == "equine respiratory 2: disorders of the urt - part a":
        if "anatomical components of the guttural pouches" in lower:
            return [
                q(
                    "The equine guttural pouch is divided into medial and lateral compartments by which structure?",
                    ["Stylohyoid bone", "Epiglottis", "Cricoid cartilage", "Temporohyoid joint capsule"],
                    0,
                    "Correct. The stylohyoid bone divides each guttural pouch into medial and lateral compartments.",
                ),
                q(
                    "The equine guttural pouch is best described as a diverticulum of which structure?",
                    ["Auditory tube", "Trachea", "Oesophagus", "Pleural cavity"],
                    0,
                    "Correct. The guttural pouches are auditory tube diverticula.",
                ),
            ]
        if "key nerves and blood vessels associated with the guttural pouches" in lower:
            return [
                q(
                    "Which artery is closely associated with the equine guttural pouch and therefore clinically important in guttural pouch disease?",
                    ["Internal carotid artery", "Femoral artery", "Renal artery", "Pulmonary artery"],
                    0,
                    "Correct. The internal carotid artery is one of the major vessels closely related to the guttural pouch.",
                ),
                q(
                    "Damage to which nerve associated with the guttural pouch could contribute to laryngeal dysfunction?",
                    ["Vagus nerve", "Optic nerve", "Olfactory nerve", "Vestibulocochlear nerve only"],
                    0,
                    "Correct. Cranial nerves associated with the guttural pouch include the vagus, which is clinically important.",
                ),
            ]
        if "soft palate and larynx" in lower or "obligate nasal breathing" in lower:
            return [
                q(
                    "Why is the relationship between the soft palate and larynx clinically important in the horse?",
                    ["It underlies obligate nasal breathing and some upper airway disorders", "It determines glomerular filtration rate", "It only affects tooth eruption", "It is relevant only during thoracic surgery"],
                    0,
                    "Correct. This anatomical relationship is central to equine upper airway function.",
                ),
                q(
                    "What is meant by the horse being an obligate nasal breather?",
                    ["Normal airflow is through the nasal passages rather than routine oral breathing", "The horse breathes equally well through the mouth and nose", "The horse breathes through the guttural pouch", "The horse cannot breathe during swallowing"],
                    0,
                    "Correct. Horses normally rely on nasal airflow because of their upper airway anatomy.",
                ),
            ]
        if "endoscopic images" in lower:
            return [
                q(
                    "Which paired laryngeal structure is commonly assessed for symmetry on equine endoscopy?",
                    ["Arytenoid cartilages", "Nasal septa", "Parotid glands", "Tympanic bullae"],
                    0,
                    "Correct. Arytenoid symmetry and movement are key features assessed on endoscopy.",
                ),
                q(
                    "Which structure appears rostral to the glottis and helps protect the airway during swallowing?",
                    ["Epiglottis", "Frontal sinus", "Thyroid gland", "Soft palate muscle only"],
                    0,
                    "Correct. The epiglottis is an important laryngeal landmark on endoscopy.",
                ),
            ]
        if "identify the cartilages of the equine larynx" in lower:
            return [
                q(
                    "Which cartilage forms the ring-like base of the larynx?",
                    ["Cricoid cartilage", "Arytenoid cartilage", "Epiglottic cartilage", "Corniculate process"],
                    0,
                    "Correct. The cricoid cartilage forms the ring-like base of the larynx.",
                ),
                q(
                    "Which cartilage is leaf-shaped and lies rostral to the laryngeal inlet?",
                    ["Epiglottic cartilage", "Cricoid cartilage", "Thyroid cartilage", "Arytenoid cartilage"],
                    0,
                    "Correct. The epiglottic cartilage is the leaf-shaped rostral cartilage of the larynx.",
                ),
            ]
        if "cricoarytenoideus dorsalis" in lower:
            return [
                q(
                    "What is the main action of the cricoarytenoideus dorsalis muscle in the horse?",
                    ["Abduction of the arytenoid cartilage to open the airway", "Closure of the nostrils during exercise", "Elevation of the soft palate", "Flexion of the neck"],
                    0,
                    "Correct. The cricoarytenoideus dorsalis is the main abductor of the arytenoid cartilage.",
                ),
                q(
                    "Which nerve supplies the cricoarytenoideus dorsalis muscle?",
                    ["Recurrent laryngeal nerve", "Facial nerve", "Hypoglossal nerve", "Glossopharyngeal nerve"],
                    0,
                    "Correct. The recurrent laryngeal nerve supplies this muscle.",
                ),
            ]
        return [
            q(
                "Which structure is a paired air-filled diverticulum of the auditory tube in the horse?",
                ["Guttural pouch", "Frontal sinus", "Pleural recess", "Ventriculus"],
                0,
                "Correct. The guttural pouches are paired diverticula unique to equids.",
            ),
            q(
                "Why is the relationship between the soft palate and larynx important in horses?",
                ["It underpins obligate nasal breathing", "It allows routine mouth breathing at rest", "It determines renal blood flow", "It is closely linked to upper airway function"],
                0,
                "Correct. Horses are obligate nasal breathers because of this anatomical arrangement.",
            ),
        ]

    if "describe how to achieve halsted" in lower and "lavage and suction" in lower:
        return [
            q(
                "Which action best reflects Halsted's principles during surgery?",
                ["Gentle tissue handling with meticulous haemostasis", "Forceful retraction to maximise exposure regardless of trauma", "Delaying haemostasis until skin closure", "Avoiding lavage in contaminated surgery"],
                0,
                "Correct. Halsted's principles emphasise gentle handling and careful haemostasis.",
            ),
            q(
                "Why is appropriate lavage useful during surgery?",
                ["It helps remove debris and reduce contamination from the surgical field", "It replaces aseptic technique", "It makes haemostasis unnecessary", "It is used only in thoracic surgery"],
                0,
                "Correct. Lavage helps maintain a cleaner field and reduce contamination burden.",
            ),
        ]

    if lower == "list the main cellular and subcellular structures and processes that are vulnerable to injury and damage; and explain the potential consequences that may result from injury to these structures and processes.":
        return [
            q(
                "Which organelle is particularly vulnerable to injury leading to ATP depletion?",
                ["Mitochondrion", "Golgi apparatus only", "Centrosome", "Nucleolus only"],
                0,
                "Correct. Mitochondrial injury impairs oxidative phosphorylation and ATP production.",
            ),
            q(
                "What can result from damage to plasma membrane integrity?",
                ["Loss of ionic homeostasis and cell swelling", "Immediate increased mitosis", "Sterile mineralisation of the entire organ", "Formation of mature fibrous tissue"],
                0,
                "Correct. Membrane damage disrupts ion gradients and contributes to cell injury and death.",
            ),
        ]

    if lower == "describe different needle types and when to choose each":
        return [
            q(
                "Which needle type is generally preferred for skin closure?",
                ["Reverse cutting needle", "Blunt needle", "Taper needle only", "Trocar needle"],
                0,
                "Correct. Reverse cutting needles resist cut-out in tougher tissues such as skin.",
            ),
            q(
                "Which needle is commonly chosen for delicate soft tissues such as bowel or bladder?",
                ["Taper point needle", "Reverse cutting needle", "Orthopaedic Steinmann pin", "Hypodermic needle for all suture work"],
                0,
                "Correct. Taper needles spread rather than cut delicate tissue.",
            ),
        ]

    if lower == "describe the different business models of veterinary practice ownership":
        return [
            q(
                "Which is a recognised veterinary practice ownership model?",
                ["Independent ownership", "Pulmonary ownership", "Synovial ownership", "Neuromuscular ownership"],
                0,
                "Correct. Independent ownership is one of the common practice ownership models.",
            ),
            q(
                "How can a corporate ownership model differ from an independently owned practice?",
                ["Decision-making and financial control may be structured through a larger group", "It prevents all clinical autonomy in every case", "It cannot employ veterinary surgeons", "It only exists in equine practice"],
                0,
                "Correct. Corporate structures can centralise some business decisions relative to independents.",
            ),
        ]

    if lower == "explain the pathophysiological factors involved in the development of effusions":
        return [
            q(
                "Which Starling-related change promotes formation of an effusion?",
                ["Increased hydrostatic pressure", "Increased oncotic pressure within vessels", "Improved lymphatic drainage", "Reduced vascular permeability"],
                0,
                "Correct. Increased hydrostatic pressure is a major mechanism promoting fluid accumulation.",
            ),
            q(
                "How can hypoalbuminaemia contribute to an effusion?",
                ["By lowering plasma oncotic pressure and favouring fluid movement out of vessels", "By increasing blood viscosity only", "By causing bronchoconstriction", "By directly lysing mesothelial cells"],
                0,
                "Correct. Reduced oncotic pressure decreases fluid retention within the vasculature.",
            ),
        ]

    if lower == "explain the typical pathological changes that occur during acute inflammation of the airways":
        return [
            q(
                "Which lesion is most typical of acute inflammation in the airways?",
                ["Mucosal hyperaemia with oedema and neutrophilic exudation", "Mature fibrous scarring as the first change", "Diffuse mineralisation of bronchial cartilage", "Complete loss of all airway secretions"],
                0,
                "Correct. Acute airway inflammation typically produces vascular change, oedema, and inflammatory exudate.",
            ),
            q(
                "Why do airway secretions often increase during acute airway inflammation?",
                ["Inflammatory mediators stimulate mucus production and leakage of protein-rich fluid", "Acute inflammation shuts down all glandular secretion", "Secretions increase only in chronic neoplasia", "Mucus production is separate from acute inflammation"],
                0,
                "Correct. Acute inflammation increases both mucus secretion and inflammatory exudation.",
            ),
        ]

    if lower == "list appropriate questions to ask the owner of an emergency case both over the telephone and in the clinic and explain why gaining this information is important":
        return [
            q(
                "Which question is especially important when taking an emergency call?",
                ["What are the main current signs and when did they start?", "What is the patient's favourite toy?", "What colour is the clinic waiting room?", "Which flea product was used two years ago in another pet?"],
                0,
                "Correct. Immediate signs and timing help triage urgency and prepare for arrival.",
            ),
            q(
                "Why is history-taking important even in an emergency?",
                ["It supports triage, prioritisation, and immediate decision-making", "It replaces physical examination completely", "It is only useful after discharge", "It matters only for insurance claims"],
                0,
                "Correct. Key history can change triage priorities and early treatment choices.",
            ),
        ]

    if lower == "to describe the microbiological indicators used to determine whether food is fit to eat; to summarise the methods to monitor microbial contamination at slaughter and during the production of foods from animal origin; to explain the processes involved in food spoilage; to outline the indicators of food spoilage; to describe relevant food preservation methods to prevent spoilage":
        return [
            q(
                "Which finding is commonly used as an indicator of microbial contamination in food production monitoring?",
                ["Indicator organism counts", "Packed cell volume", "Serum fructosamine", "Synovial protein concentration"],
                0,
                "Correct. Indicator organisms are used to assess hygiene and contamination risk.",
            ),
            q(
                "Which preservation method helps limit microbial spoilage of foods of animal origin?",
                ["Chilling", "Leaving food at ambient temperature for longer", "Repeated thawing and refreezing", "Increasing surface contamination"],
                0,
                "Correct. Chilling slows microbial growth and helps preserve food quality and safety.",
            ),
        ]

    if "spectrum of activity varies between drugs" in lower and "interpret information about an individual drug" in lower:
        return [
            q(
                "What does a 'broad-spectrum' antibacterial generally imply?",
                ["Activity against a wider range of bacterial groups", "Activity only against one bacterial species", "Guaranteed effectiveness against all pathogens", "Greater anaesthetic potency"],
                0,
                "Correct. Broad-spectrum drugs act against a wider range of organisms than narrow-spectrum drugs.",
            ),
            q(
                "Why is a narrow-spectrum drug often preferred when suitable?",
                ["It may better target the likely pathogen while reducing unnecessary collateral selection pressure", "It is always cheaper than all broad-spectrum drugs", "It never needs dosing accurately", "It removes the need for diagnosis"],
                0,
                "Correct. Stewardship favours the narrowest effective option where appropriate.",
            ),
        ]

    if lower == "understand the depth of veterinary involvement in government in control and approaches to animal health and welfare as well as human foodborne disease.":
        return [
            q(
                "Why are veterinarians involved in government approaches to foodborne disease?",
                ["Because veterinary roles span animal health, surveillance, welfare, and food-chain safety", "Because foodborne disease sits apart from animal health", "Because only laboratories influence food safety policy", "Because veterinarians work only in companion animal clinics"],
                0,
                "Correct. Veterinary involvement is important across animal-source food safety and disease control.",
            ),
            q(
                "Which area commonly involves veterinarians in government service?",
                ["Disease control and surveillance", "Architectural planning for housing estates", "Meteorological forecasting only", "Teaching human dentistry only"],
                0,
                "Correct. Veterinarians contribute directly to surveillance and animal health control systems.",
            ),
        ]

    if lower == "list the main hormones used in veterinary medicine to mimic or suppress functions of the hypothalamus, pituitary, gonads and other reproductive organs. • describe aspects of the pharmacology, including pharmacodynamics and side effects, of reproductive hormones relevant to their use in veterinary medicine. • describe specific indications for the use of reproductive hormones in veterinary medicine, and their mechanisms of action utilised for specific indications.":
        return [
            q(
                "Which hormone analogue is commonly used to induce luteolysis in veterinary reproduction?",
                ["Prostaglandin F2alpha analogue", "Insulin analogue", "Triiodothyronine analogue", "Loop diuretic analogue"],
                0,
                "Correct. PGF2alpha analogues are commonly used to induce luteolysis in appropriate species.",
            ),
            q(
                "Why must side effects be considered when using reproductive hormones?",
                ["Hormonal manipulation can have significant physiological effects beyond the desired reproductive outcome", "Reproductive hormones have no systemic effects", "Side effects occur only in laboratory rodents", "Dose does not influence response"],
                0,
                "Correct. Hormone therapy can affect multiple tissues and systems and must be used carefully.",
            ),
        ]

    if lower == "identify the incidence and prevalence of mastitis on the dairy industry":
        return [
            q(
                "What does prevalence describe in relation to mastitis?",
                ["The proportion of animals or quarters affected at a given time", "The number of new cases arising over time", "The severity score of one individual case", "The milk withdrawal period after treatment"],
                0,
                "Correct. Prevalence is the proportion affected at a specific time point or period.",
            ),
            q(
                "Why is mastitis epidemiology important to the dairy industry?",
                ["It affects milk yield, quality, costs, and herd-level decision-making", "It is only relevant to beef systems", "It does not influence culling or treatment decisions", "It matters only after total herd depopulation"],
                0,
                "Correct. Mastitis has major welfare and economic consequences in dairy production.",
            ),
        ]

    if lower == "discuss the different treatment options for hyperthyroidism in cats including medical management, surgical management, radioactive iodine, and iodine-restricted diets.":
        return [
            q(
                "Which treatment is often considered definitive for feline hyperthyroidism without requiring thyroidectomy?",
                ["Radioactive iodine therapy", "Methadone sedation", "Loop diuretic therapy", "Insulin therapy"],
                0,
                "Correct. Radioactive iodine is a common definitive treatment for feline hyperthyroidism.",
            ),
            q(
                "Why is methimazole commonly used in feline hyperthyroidism?",
                ["It provides medical control of excess thyroid hormone production", "It permanently ablates thyroid tissue in one dose", "It is a sedative for short procedures", "It acts by supplementing iodine intake"],
                0,
                "Correct. Methimazole is widely used for medical management of feline hyperthyroidism.",
            ),
        ]

    if lower == "list the different surgical options to treat splenic and pancreatic surgical diseases​​":
        return [
            q(
                "Which surgical option may be used for splenic disease in small animals?",
                ["Splenectomy", "Pericardiectomy", "Cystotomy", "Episioplasty"],
                0,
                "Correct. Splenectomy is a standard surgical option for many splenic diseases.",
            ),
            q(
                "Which pancreatic condition may require surgical intervention in selected cases?",
                ["Pancreatic mass or focal pancreatic disease", "Stable physiological hyperglycaemia after feeding", "Routine oestrus in a queen", "Benign lipoma of the tail tip"],
                0,
                "Correct. Some focal pancreatic diseases are managed surgically.",
            ),
        ]

    if lower == "to describe cutting edge approaches to the investigation and management of feline hyperthyroidism; to identify career opportunities within the clinical or research specialism":
        return [
            q(
                "Which investigation is commonly relevant when planning management of feline hyperthyroidism?",
                ["Assessment of thyroid status alongside evaluation of concurrent disease such as renal function", "Routine hoof trimming", "Bile acid stimulation in every case as the sole test", "Assessment of equine airway noise"],
                0,
                "Correct. Hyperthyroid cats often need thyroid assessment alongside evaluation of concurrent disease.",
            ),
            q(
                "Which path represents a genuine opportunity within clinical or research specialisation?",
                ["Advanced clinical training or research focused on endocrine disease", "Leaving all evidence appraisal to non-veterinary staff", "Avoiding all postgraduate study", "Only non-clinical work outside animal health"],
                0,
                "Correct. Endocrine medicine can lead to both specialist clinical and research careers.",
            ),
        ]

    if lower == "to outline the radiographic projections that are used to image the thorax in small animals; to identify normal structures and physiological variations on a thoracic radiograph; to identify common pathology relating to the thoracic borders, pleural cavity and mediastinum":
        return [
            q(
                "Which projection pair is commonly used for routine thoracic radiography in small animals?",
                ["Orthogonal views such as lateral and ventrodorsal or dorsoventral", "Only skyline views", "Only oblique pelvic projections", "Only flexed carpal views"],
                0,
                "Correct. Thoracic studies typically require orthogonal projections.",
            ),
            q(
                "Which structure lies within the pleural cavity rather than the mediastinum?",
                ["Lung lobes", "Heart base", "Trachea", "Oesophagus in the mediastinal compartment"],
                0,
                "Correct. The lungs occupy the pleural cavities, whereas many other thoracic structures lie within the mediastinum.",
            ),
        ]

    if lower == "explain how compromise of the respiratory defence mechanisms predisposes to the development of respiratory disease":
        return [
            q(
                "Which respiratory defence mechanism helps remove inhaled particulates from the airways?",
                ["Mucociliary clearance", "Renal tubular secretion", "Hepatic glycogenesis", "Synovial fluid turnover"],
                0,
                "Correct. Mucociliary clearance is a key respiratory defence against inhaled material.",
            ),
            q(
                "Why does impaired mucociliary function predispose to respiratory disease?",
                ["Pathogens and debris are cleared less effectively from the airways", "It directly causes hyperthyroidism", "It prevents lung inflation", "It increases erythrocyte production only"],
                0,
                "Correct. Reduced clearance increases the chance of colonisation and infection.",
            ),
        ]

    if lower == "explain how the appearance and distribution of pneumonic lesions can help determine the type of pneumonia and the potential causes":
        return [
            q(
                "Which lesion distribution most strongly suggests bronchopneumonia?",
                ["Cranioventral consolidation", "Random multifocal cortical renal lesions", "Diffuse skeletal muscle necrosis", "Caudal tail dermatitis"],
                0,
                "Correct. Cranioventral distribution is typical of bronchopneumonia.",
            ),
            q(
                "Why is lesion distribution diagnostically useful in pneumonia?",
                ["Different causes and pneumonia types tend to produce different patterns", "Distribution has no relationship to aetiology", "Only cytology can classify pneumonia", "It is useful only in postmortem bone disease"],
                0,
                "Correct. Pattern recognition helps narrow likely pneumonia type and cause.",
            ),
        ]

    if lower == "be able to summarise the major causes of bovine respiratory disease (brd) in growing and adult cattle including:; shipping fever; ibr; farmers lung; fog fever; chronic suppurative pneumonia; diffuse fibrosing alveolitis; pulmonary thromboembolism":
        return [
            q(
                "Which condition is associated with acute pasture-associated pulmonary disease in adult cattle?",
                ["Fog fever", "Pulpy kidney", "Footrot", "Johne's disease"],
                0,
                "Correct. Fog fever is an acute atypical interstitial pneumonia associated with pasture change.",
            ),
            q(
                "Which disease is a viral cause of respiratory disease in cattle included in adult BRD differentials?",
                ["IBR", "Tetanus", "Coccidiosis", "Black disease"],
                0,
                "Correct. Infectious bovine rhinotracheitis is an important respiratory disease differential in cattle.",
            ),
        ]

    if lower == "list differential diagnoses for patients with sneezing and/or nasal discharge":
        return [
            q(
                "Which diagnosis is a common differential for chronic sneezing in a dog or cat?",
                ["Rhinitis", "Pyometra", "Pancreatitis", "Otitis externa only"],
                0,
                "Correct. Rhinitis and related nasal disease are common differentials for sneezing and discharge.",
            ),
            q(
                "Why should nasal neoplasia remain on the differential list for upper airway signs?",
                ["It can present with nasal discharge, obstruction, or sneezing", "It only causes diarrhoea", "It occurs only in horses", "It never causes unilateral signs"],
                0,
                "Correct. Nasal tumours are an important cause of upper respiratory signs in some patients.",
            ),
        ]

    if lower == "list common differential diagnoses for coughing":
        return [
            q(
                "Which is a common respiratory differential diagnosis for coughing in small animals?",
                ["Tracheobronchitis", "Pyometra", "Interdigital cyst", "Uveitis only"],
                0,
                "Correct. Tracheobronchitis is a common cause of coughing.",
            ),
            q(
                "Why should cardiac disease be considered in some coughing patients?",
                ["Because cardiogenic pulmonary changes can contribute to cough in some cases", "Because all coughs are caused by the heart", "Because coughing excludes respiratory disease", "Because the heart cannot affect the lungs"],
                0,
                "Correct. Some coughing patients have cardiopulmonary rather than purely airway disease.",
            ),
        ]

    if lower == "recognise patients in respiratory distress and describe how to localise the likely problem":
        return [
            q(
                "Which sign should make you suspect significant respiratory distress?",
                ["Open-mouth breathing with increased effort", "Normal quiet resting respiration", "Sleeping in lateral recumbency after exercise", "Brief panting in a hot room with rapid recovery"],
                0,
                "Correct. Marked effort or open-mouth breathing indicates potential respiratory emergency.",
            ),
            q(
                "What feature helps localise upper rather than lower airway disease?",
                ["Inspiratory noise or stridor", "Crackles over the lung fields only", "Abdominal distension without dyspnoea", "Polyuria with normal breathing"],
                0,
                "Correct. Upper airway obstruction commonly produces noisy inspiratory airflow.",
            ),
        ]

    if lower == "to define the following pathological conditions and their surgical treatment:​; brachycephalic obstructive airway syndrome (boas)​; laryngeal collapse​; laryngeal paralysis​; tracheal collapse​; to provide the indications for temporary and permanent tracheostomies​; to provide a basic understanding of the following surgical techniques​; alar fold excision​; staphylectomy​; laryngeal saccule excision​; laryngoplasties​; tracheal stenting (intra and extra luminal) ​; temporary tracheostomy​; permanent tracheostomy":
        return [
            q(
                "Which procedure shortens an elongated soft palate in brachycephalic airway surgery?",
                ["Staphylectomy", "Episiotomy", "Pericardiectomy", "Ovariectomy"],
                0,
                "Correct. Staphylectomy is used to shorten an elongated soft palate.",
            ),
            q(
                "When is a temporary tracheostomy most likely to be indicated?",
                ["When the upper airway needs short-term bypass to maintain ventilation", "For routine treatment of cystitis", "To manage chronic otitis externa", "As first-line treatment for every coughing patient"],
                0,
                "Correct. Temporary tracheostomy is used when upper airway obstruction requires short-term airway bypass.",
            ),
        ]

    if lower == "describe the function and innervation of the cricoarytenoideus dorsalis muscle in the horse":
        return [
            q(
                "What is the main function of the cricoarytenoideus dorsalis muscle?",
                ["Abduction of the arytenoid cartilage to open the airway", "Closure of the glottis during swallowing", "Flexion of the atlanto-occipital joint", "Retraction of the soft palate"],
                0,
                "Correct. The cricoarytenoideus dorsalis is the principal abductor of the arytenoid cartilage.",
            ),
            q(
                "Which nerve innervates the cricoarytenoideus dorsalis muscle in the horse?",
                ["Recurrent laryngeal nerve", "Facial nerve", "Phrenic nerve", "Hypoglossal nerve"],
                0,
                "Correct. The recurrent laryngeal nerve supplies the intrinsic laryngeal muscles including CAD.",
            ),
        ]

    if lower == "list the common or important infectious respiratory diseases affecting horses":
        return [
            q(
                "Which is an important infectious respiratory disease of horses?",
                ["Equine influenza", "Pulpy kidney", "Bovine RSV", "Canine parvovirus enteritis"],
                0,
                "Correct. Equine influenza is a major infectious respiratory disease in horses.",
            ),
            q(
                "Which bacterial disease is a classic contagious upper respiratory disease of horses?",
                ["Strangles", "Footrot", "Johne's disease", "Tetanus"],
                0,
                "Correct. Strangles is a major contagious bacterial respiratory disease of horses.",
            ),
        ]

    if lower == "briefly describe clinical signs, aetiopathogenesis, diagnostic approach and treatment options for other selected lower respiratory tract disorders (exercise-induced pulmonary haemorrhage, pneumonia, pleuro-pneumonia, parasitic conditions); differentiate lower respiratory tract and upper respiratory tract disease classifications based on typical presenting signs":
        return [
            q(
                "Which sign is more suggestive of lower than upper respiratory tract disease in a horse?",
                ["Abnormal lung sounds on auscultation with increased respiratory effort", "Inspiratory stridor during exercise only", "Nasal airflow noise localised to the larynx", "Dysphagia without cough"],
                0,
                "Correct. Lower respiratory disease more often produces abnormal pulmonary sounds and effort.",
            ),
            q(
                "Which lower respiratory disorder is associated with blood in the airways after strenuous exercise?",
                ["Exercise-induced pulmonary haemorrhage", "Guttural pouch mycosis", "Ethmoid haematoma", "Dorsal displacement of the soft palate"],
                0,
                "Correct. EIPH is characterised by exercise-associated bleeding into the airways.",
            ),
        ]

    if lower == "list the normal parameters for a cow and calf":
        return [
            q(
                "Which parameter set is closest to normal for an adult cow at rest?",
                ["Temperature about 38.0-39.3 C, pulse about 48-84 bpm, respiration about 10-30 breaths/min", "Temperature 35 C, pulse 20 bpm, respiration 2 breaths/min", "Temperature 41.5 C, pulse 120 bpm, respiration 50 breaths/min", "Temperature 37 C, pulse 10 bpm, respiration 60 breaths/min"],
                0,
                "Correct. Those values are broadly consistent with normal adult bovine TPR ranges.",
            ),
            q(
                "Compared with an adult cow, a healthy young calf commonly has which difference?",
                ["A higher normal heart rate", "A lower normal temperature than 35 C", "No measurable respiration rate", "A slower pulse than a sedated adult cow"],
                0,
                "Correct. Calves generally have a faster normal heart rate than adult cattle.",
            ),
        ]

    if lower == "identify kit required to make the most of the session on the farm":
        return [
            q(
                "Which item is basic essential kit for a routine bovine clinical examination on farm?",
                ["Stethoscope", "Ophthalmoscope for slit-lamp surgery", "Bone saw", "Arthroscope"],
                0,
                "Correct. A stethoscope is core clinical kit for on-farm examination.",
            ),
            q(
                "Why is preparation of the right clinical kit important before a farm visit?",
                ["It improves efficiency, safety, and the quality of the examination", "It removes the need for hygiene measures", "It guarantees a diagnosis before arrival", "It is only relevant for equine work"],
                0,
                "Correct. Appropriate equipment supports safe and effective clinical assessment on farm.",
            ),
        ]

    if lower == "to list zoonotic disease caused by honey, and to explain how these may be prevented; to describe the national surveillance scheme carried out for honey in the uk.":
        return [
            q(
                "Which hazard is an important food-safety concern associated with honey?",
                ["Clostridium botulinum spores", "Bovine tuberculosis bacilli as the main routine hazard", "Salmon louse infestation", "Pasteurella multocida in every jar"],
                0,
                "Correct. Honey can contain C. botulinum spores, which is why it is not recommended for infants.",
            ),
            q(
                "Why is surveillance of honey products relevant to public health?",
                ["It helps detect contaminants or hazards and supports food safety monitoring", "It is used only to estimate hive colour variation", "It replaces all apiary inspections", "It sits outside zoonotic risk"],
                0,
                "Correct. Surveillance helps identify hazards and supports safe honey production.",
            ),
        ]

    if lower == "summarise the risks posed by unsustainable farming practices and climate change.":
        return [
            q(
                "How can climate change increase food-safety or animal-health risk?",
                ["By altering pathogen ecology, vector distribution, and environmental stressors", "By eliminating all zoonotic disease pressure", "By making surveillance unnecessary", "By preventing contamination of food products"],
                0,
                "Correct. Climate and environmental change can alter disease and contamination risks.",
            ),
            q(
                "Which farming practice is least consistent with sustainability?",
                ["Routine resource use that degrades ecosystems and increases long-term disease risk", "Targeted management that protects environmental health", "Monitoring for emerging risks", "Adapting husbandry to reduce avoidable waste"],
                0,
                "Correct. Unsustainable practices can compromise both production and public-health resilience.",
            ),
        ]

    if lower == "explain why scientific assessment of animal welfare is needed":
        return [
            q(
                "Why is scientific welfare assessment preferred over impression alone?",
                ["It provides structured, evidence-based evaluation of the animal's state", "It removes the need to observe animals directly", "It can be replaced entirely by production data", "It only matters in laboratory species"],
                0,
                "Correct. Welfare assessment should be systematic and evidence-based rather than purely subjective.",
            ),
            q(
                "Which is an important reason to assess welfare scientifically?",
                ["To compare housing or husbandry systems using objective indicators", "To avoid measuring behaviour or health", "To focus only on economic output", "To determine ancestry rather than welfare"],
                0,
                "Correct. Scientific welfare assessment supports objective comparison and decision-making.",
            ),
        ]

    if lower == "explain how this approach can be implemented to evaluate welfare consequences of housing and husbandry":
        return [
            q(
                "Which indicator is useful when evaluating welfare consequences of housing and husbandry?",
                ["Behaviour, health, and physiological measures", "Coat colour only", "Breed name only", "Average market price only"],
                0,
                "Correct. Welfare assessment uses multiple indicators across behaviour, health, and physiology.",
            ),
            q(
                "Why should more than one type of measure be used in welfare assessment?",
                ["No single measure captures all dimensions of welfare", "One measure always fully defines welfare", "Physiological data are never relevant", "Behaviour should be ignored if production is good"],
                0,
                "Correct. Combining measures gives a fuller picture of the animal's welfare state.",
            ),
        ]

    if lower == "define and outline the different surgical diseases of the male reproductive tract:​; prostate​; scrotum / testicles​; penis / prepuce.​; to be able to apply this knowledge in the context of the differential diagnosis of reproductive pathology.​":
        return [
            q(
                "Which condition is a surgical disease of the penis or prepuce in small animals?",
                ["Paraphimosis", "Pyometra", "Mastitis", "Dystocia"],
                0,
                "Correct. Paraphimosis is a disorder affecting the penis and prepuce.",
            ),
            q(
                "Which structure is involved in prostatic disease in male reproductive surgery?",
                ["Accessory sex gland at the bladder neck", "Ovary", "Uterine horn", "Vulva"],
                0,
                "Correct. The prostate is an accessory sex gland relevant to male reproductive tract pathology.",
            ),
        ]

    if lower == "briefly describe the following surgical techniques for the management of these conditions:​; prostatic cyst resection; prostatic omentalisation​; urethropexy​; phimosis​; paraphimosis":
        return [
            q(
                "What is the aim of prostatic omentalisation?",
                ["To improve drainage and healing of a prostatic cavity or abscess", "To ligate the spermatic cord during castration", "To close the vulva after episiotomy", "To fix the stomach to the body wall"],
                0,
                "Correct. Omentalisation promotes drainage and vascular support in selected prostatic lesions.",
            ),
            q(
                "Which technique is used to manage recurrent preputial entrapment or inability to replace the penis?",
                ["Surgery for paraphimosis", "Ovariohysterectomy", "Thoracostomy tube placement", "Patellar desmotomy"],
                0,
                "Correct. Surgical correction may be needed for problematic paraphimosis.",
            ),
        ]

    if lower == "define and outline the different surgical diseases of the female reproductive tract:​; ovaries​; uterus​; vagina; vulva​; mammary glands​; to be able to apply this knowledge in the context of the differential diagnosis of reproductive pathology​":
        return [
            q(
                "Which condition is a surgical disease of the female reproductive tract in small animals?",
                ["Pyometra", "Paraphimosis", "Prostatic abscess", "Urethral sphincter mechanism incompetence only"],
                0,
                "Correct. Pyometra is a major surgical condition of the female reproductive tract.",
            ),
            q(
                "Which tissue group is included in female reproductive surgical pathology?",
                ["Mammary glands", "Prostate", "Prepuce", "Spermatic cord"],
                0,
                "Correct. Mammary disease is an important part of female reproductive surgery teaching.",
            ),
        ]

    if lower == "briefly describe the following surgical techniques for the management of these conditions:; episiotomy​; vulvoplasty / episioplasty​; regional mastectomy​; unilateral / bilateral mastectomy":
        return [
            q(
                "What is the purpose of an episiotomy?",
                ["To enlarge access to the vestibule or vagina for treatment or delivery-related procedures", "To remove the ovaries via a flank approach", "To stabilise the stifle joint", "To drain the frontal sinus"],
                0,
                "Correct. Episiotomy improves access to the vestibule or vagina when needed.",
            ),
            q(
                "When might mastectomy be indicated in small-animal reproductive surgery?",
                ["Management of selected mammary neoplasms", "Routine treatment of pyometra", "Correction of paraphimosis", "Management of a prostatic cyst"],
                0,
                "Correct. Mastectomy is used for selected mammary gland diseases, including neoplasia.",
            ),
        ]

    if lower == "discuss termination of pregnancy/abortion in bitches and queens":
        return [
            q(
                "Which factor is important when discussing pregnancy termination in a bitch or queen?",
                ["Stage of gestation and the risks and expected effects of the chosen method", "Coat length only", "The patient's nail colour", "Whether the owner prefers liquid medication regardless of indication"],
                0,
                "Correct. Timing and method strongly affect efficacy, risk, and expected outcome.",
            ),
            q(
                "Why should owners be counselled carefully before medical termination of pregnancy?",
                ["Because treatment choice, timing, side effects, and follow-up all influence outcome", "Because termination never has complications", "Because diagnosis of pregnancy is unnecessary first", "Because queens and bitches are managed identically in every case"],
                0,
                "Correct. Decision-making requires understanding risks, follow-up, and case-specific factors.",
            ),
        ]

    if lower == "describe the benefits, risks, timing, behavioural and health consequences of neutering":
        return [
            q(
                "Why does timing matter when discussing neutering?",
                ["The balance of benefits and risks can vary with age, sex, species, and intended role", "Timing only affects coat colour", "Timing is irrelevant once the animal is over eight weeks", "Timing matters only in male rabbits"],
                0,
                "Correct. Timing influences reproductive, orthopaedic, behavioural, and other health considerations.",
            ),
            q(
                "Which is a potential benefit of neutering in some patients?",
                ["Prevention of unwanted reproduction", "Guaranteed elimination of all behaviour problems", "Prevention of all cancers in every species", "Removal of all need for owner counselling"],
                0,
                "Correct. Population control is a clear benefit, but risks and limitations must still be discussed.",
            ),
        ]

    if lower == "discuss the management of some common abnormalities of reproductive function seen in sa veterinary practice; including:":
        return [
            q(
                "What is the first step in managing an abnormality of reproductive function?",
                ["Define the problem with history, examination, and targeted diagnostics", "Choose surgery before confirming the diagnosis", "Assume all infertility cases are behavioural", "Treat empirically without considering cycle stage"],
                0,
                "Correct. Management starts with proper characterisation of the reproductive problem.",
            ),
            q(
                "Why do reproductive abnormalities often require case-specific management?",
                ["Cause, breeding value, timing, and owner goals all affect the best plan", "All reproductive disorders are treated identically", "Only age matters", "Management depends only on the price of the patient"],
                0,
                "Correct. Reproductive cases require tailored plans based on diagnosis and context.",
            ),
        ]

    if lower == "apply understanding of the consequences of neutering to decision making about neutering in individual dogs, cats and rabbits":
        return [
            q(
                "Which approach best reflects good neutering decision-making for an individual patient?",
                ["Balance species, sex, age, health, behaviour, and owner circumstances", "Recommend the same timing and method for every patient", "Ignore the owner's management goals", "Base the decision only on breed popularity"],
                0,
                "Correct. Neutering decisions should be individualised rather than one-size-fits-all.",
            ),
            q(
                "Why might neutering advice differ between a rabbit and a dog?",
                ["Species differ in reproductive biology, disease risks, and management implications", "There are no meaningful species differences", "Only dogs can be neutered surgically", "Rabbits do not have behaviour-related neutering considerations"],
                0,
                "Correct. Species differences are central to good neutering advice.",
            ),
        ]

    if lower == "create a glossary of terms about equine breeding; briefly outline normal breeding methodologies in the horse; including natural covering, artificial insemination (ai) and embryo transfer(et) and the rationale behind them; and routine testing for the mare and stallion":
        return [
            q(
                "Which breeding method allows semen collection from the stallion and insemination of the mare without natural covering?",
                ["Artificial insemination", "Episiotomy", "Castration", "Embryo reduction"],
                0,
                "Correct. Artificial insemination separates semen collection from mating.",
            ),
            q(
                "Why might embryo transfer be used in equine breeding?",
                ["To obtain a foal from a valuable mare while allowing her to continue athletic work or breeding management", "To diagnose laminitis", "To prevent all venereal disease without testing", "To replace routine mare examination"],
                0,
                "Correct. Embryo transfer can help manage valuable mares while still producing offspring.",
            ),
        ]

    if lower == "explain a logical approach to the routine management of horses at stud":
        return [
            q(
                "Which factor is central to routine stud management?",
                ["Monitoring mares and stallions with breeding, health, and biosecurity planning", "Ignoring reproductive records once the season starts", "Using only natural covering regardless of risk", "Managing all mares on identical dates without examination"],
                0,
                "Correct. Stud management depends on coordinated breeding, health, and record systems.",
            ),
            q(
                "Why are records important in stud management?",
                ["They support breeding decisions, timing, traceability, and problem solving", "They only matter for insurance claims", "They replace reproductive examination", "They are unnecessary if one stallion is used"],
                0,
                "Correct. Accurate records improve timing and reproductive management.",
            ),
        ]

    if lower == "describe the techniques commonly used for equine castration; justify selection of a suitable technique for equine castration based on a clinical situation; taking into account logistics, costs, risks, potential complications etc":
        return [
            q(
                "Which factor can influence the choice between standing and recumbent equine castration?",
                ["Temperament, facilities, and anaesthetic or logistical risk", "Coat colour only", "Whether the horse has a white blaze", "The current moon phase"],
                0,
                "Correct. Technique selection depends on patient, environment, and risk profile.",
            ),
            q(
                "Which complication should be discussed before equine castration?",
                ["Haemorrhage", "Pyometra", "Rumen acidosis", "Metacarpal fracture in every case"],
                0,
                "Correct. Haemorrhage is an important recognised complication of equine castration.",
            ),
        ]

    if lower == "briefly describe the indications and techniques used for ovariectomy in a horse":
        return [
            q(
                "Which indication may justify ovariectomy in a mare?",
                ["Removal of an abnormal ovary such as a granulosa-theca cell tumour", "Routine treatment of laminitis", "Management of guttural pouch mycosis", "Treatment of dorsal displacement of the soft palate"],
                0,
                "Correct. Ovariectomy may be indicated for ovarian pathology such as GTCTs.",
            ),
            q(
                "Which approach may be used for equine ovariectomy in suitable cases?",
                ["Flank or laparoscopic approach", "Paracostal nephrectomy only", "Thoracoscopic lung lobectomy approach", "Mandibulotomy"],
                0,
                "Correct. Equine ovariectomy can be performed via open flank or minimally invasive approaches.",
            ),
        ]

    if lower == "explain the legal basis which demands the use of local anaesthesia in castration and disbudding, and designates these as acts of veterinary surgery which may be derogated to trained farm staff only under certain specific conditions":
        return [
            q(
                "Why is local anaesthesia legally important for certain farm procedures such as disbudding or castration?",
                ["Because legislation requires pain control and restricts who may perform these procedures under specified conditions", "Because it improves coat growth only", "Because all restraint methods are illegal", "Because local anaesthesia replaces the need for operator training"],
                0,
                "Correct. Law and welfare requirements govern analgesia and who may perform these procedures.",
            ),
            q(
                "What does derogation mean in this context?",
                ["That trained non-veterinary personnel may perform certain acts only under specific legal conditions", "That any member of the public may operate freely", "That local anaesthesia is optional in all calves", "That legislation does not apply on farm"],
                0,
                "Correct. Derogation allows specified acts only within defined legal limits.",
            ),
        ]

    if lower == "discuss the advantages and disadvantages of the different approaches where these exist; advise farmers on post-operative management, expected prognosis and likely complications of the common surgical conditions; have knowledge of techniques available for urolithiasis":
        return [
            q(
                "Which postoperative advice is important after common farm-animal reproductive surgery?",
                ["Monitor for swelling, infection, appetite changes, and delayed healing", "Ignore the wound unless the animal stops eating completely", "Return immediately to breeding activity without observation", "Assume complications cannot occur after discharge"],
                0,
                "Correct. Postoperative monitoring and farmer guidance are important for early complication recognition.",
            ),
            q(
                "Which problem is a recognised complication to consider in surgical management of urolithiasis?",
                ["Re-obstruction", "Milk fever as the defining surgical complication", "Laminitis in every case", "Third eyelid prolapse as the main sequel"],
                0,
                "Correct. Urolithiasis procedures can be complicated by obstruction recurrence and urinary tract issues.",
            ),
        ]

    if lower == "summarise common behavioural problems in horses":
        return [
            q(
                "Which of the following is a recognised equine behavioural problem?",
                ["Crib-biting", "Pulpy kidney", "Patellar luxation", "Diabetes insipidus"],
                0,
                "Correct. Crib-biting is a stereotypic behavioural problem in horses.",
            ),
            q(
                "Which behaviour is most likely to be classified as a stereotypy in horses?",
                ["Weaving", "Physiological grazing", "Normal social grooming", "Yawning after exercise"],
                0,
                "Correct. Weaving is a classic stereotypic behaviour associated with management and welfare issues.",
            ),
        ]

    if lower == "identify the impact of behavioural problems on caregivers":
        return [
            q(
                "Why do equine behavioural problems matter for caregivers as well as horses?",
                ["They can increase injury risk, time burden, stress, and financial cost", "They only affect breeding indices", "They have no effect once a diagnosis is made", "They matter only in laboratory settings"],
                0,
                "Correct. Behaviour problems can affect both human safety and caregiver wellbeing.",
            ),
            q(
                "Which consequence is a realistic caregiver impact of a dangerous equine behaviour problem?",
                ["Reduced handler confidence and increased risk of injury", "Automatic improvement in owner compliance", "Guaranteed reduction in veterinary costs", "Improved trailer loading without training"],
                0,
                "Correct. Caregiver burden includes safety, time, cost, and emotional impact.",
            ),
        ]

    if lower == "explain how to approach equine behaviour cases and when to refer":
        return [
            q(
                "What is an appropriate first step when approaching an equine behaviour case?",
                ["Take a thorough history and rule out pain or medical contributors", "Assume the problem is always disobedience", "Begin aversive training immediately", "Refer every case before taking a history"],
                0,
                "Correct. Behaviour assessment should begin with history, context, and exclusion of medical causes.",
            ),
            q(
                "When is referral particularly appropriate in an equine behaviour case?",
                ["When the problem is high risk, complex, or outside the clinician's expertise", "Only when the horse is under one year old", "Only for problems involving feeding", "Referral is never needed in behaviour work"],
                0,
                "Correct. Dangerous, complex, or specialist cases should be referred appropriately.",
            ),
        ]

    if lower == "describe normal reproduction in cats and dogs in terms of endocrinology, physiology and behaviour.":
        return [
            q(
                "Which species is classically an induced ovulator?",
                ["The queen", "The bitch", "The ewe", "The mare"],
                0,
                "Correct. Queens are induced ovulators, whereas bitches ovulate spontaneously.",
            ),
            q(
                "Which hormone surge triggers ovulation in normal canine and feline reproduction?",
                ["Luteinising hormone", "Prolactin", "Aldosterone", "Oxytocin"],
                0,
                "Correct. An LH surge is the immediate endocrine trigger for ovulation.",
            ),
        ]

    if lower == "apply understanding of normal reproduction to describe methods to determine optimal time of mating.":
        return [
            q(
                "Which test is commonly used to help time mating in the bitch?",
                ["Serial progesterone measurement", "ACTH stimulation testing", "Faecal egg counts", "Schirmer tear testing"],
                0,
                "Correct. Progesterone testing is widely used to estimate ovulation timing in dogs.",
            ),
            q(
                "Why is vaginal cytology useful when timing mating in dogs?",
                ["It helps assess the stage of the oestrous cycle", "It confirms pregnancy immediately after mating", "It determines litter size accurately", "It replaces hormonal testing in every case"],
                0,
                "Correct. Cytology provides information about cycle stage and mating timing.",
            ),
        ]

    if lower == "identify drugs commonly used in sa reproduction.":
        return [
            q(
                "Which drug is commonly used to induce uterine contraction in small animal reproduction?",
                ["Oxytocin", "Furosemide", "Atropine", "Meloxicam"],
                0,
                "Correct. Oxytocin is commonly used for uterine contraction in appropriate reproductive settings.",
            ),
            q(
                "Which drug class is commonly used for medical management involving the reproductive axis in small animals?",
                ["Prostaglandins", "Loop diuretics", "Methylxanthines", "Aminoglycosides"],
                0,
                "Correct. Prostaglandins and related drugs are commonly used in reproductive medicine.",
            ),
        ]

    if lower == "assess pre op considerations for surgery on farm":
        return [
            q(
                "Which pre-operative factor is especially important before farm surgery?",
                ["Whether facilities, restraint, personnel, and hygiene are adequate for the procedure", "The animal's coat colour", "Whether the farmer prefers silk sutures", "The result of a Schirmer tear test"],
                0,
                "Correct. On-farm surgery requires practical planning around facilities, restraint, and asepsis.",
            ),
            q(
                "Why must withdrawal periods be considered before surgery in food-producing animals?",
                ["Drug use may affect when meat or milk can safely enter the food chain", "Withdrawal periods only apply to equine athletes", "They are only relevant after euthanasia", "They have no bearing on peri-operative planning"],
                0,
                "Correct. Food safety and legal compliance are key pre-operative considerations in farm animals.",
            ),
        ]

    if lower == "describe a general approach to paralumbar laparotomy":
        return [
            q(
                "Where is a paralumbar laparotomy typically performed in cattle?",
                ["Through the flank", "Through the ventral midline", "Through the sternum", "Through the perineum"],
                0,
                "Correct. A paralumbar approach is a flank laparotomy.",
            ),
            q(
                "What is a key reason the paralumbar fossa is used for many ruminant abdominal procedures?",
                ["It provides standing flank access to abdominal viscera", "It gives direct access to the heart", "It avoids the need for restraint", "It is the only site where local anaesthesia works"],
                0,
                "Correct. The flank approach is practical for standing surgery and abdominal access in ruminants.",
            ),
        ]

    if lower == "describe the common approach to the caesarean section; advise farmers on post-operative management, expected prognosis and likely complications of the caesarean section":
        return [
            q(
                "What is the common surgical approach for caesarean section in cattle?",
                ["Standing left flank laparotomy in many cases", "Dorsal thoracotomy", "Median sternotomy", "Perineal urethrostomy"],
                0,
                "Correct. Standing left flank approaches are commonly used for bovine caesarean section.",
            ),
            q(
                "Which is an important postoperative discussion point after a farm-animal caesarean section?",
                ["Risk of metritis, wound complications, and future fertility effects", "Only cosmetic healing of the skin scar", "Whether the animal can return to competition jumping", "That no complications are expected once surgery ends"],
                0,
                "Correct. Farmers should be advised about wound care, infection risk, prognosis, and future reproductive performance.",
            ),
        ]

    if lower == "consolidate and expand knowledge and understanding of the pathology of various types of pneumonia":
        return [
            q(
                "Which distribution is classically associated with bronchopneumonia?",
                ["Cranioventral", "Diffuse interstitial only", "Caudodorsal only", "Periarticular"],
                0,
                "Correct. Bronchopneumonia commonly has a cranioventral distribution.",
            ),
            q(
                "Which type of pneumonia is characterised by thickened alveolar septa rather than primarily airway-centred exudate?",
                ["Interstitial pneumonia", "Suppurative bronchopneumonia", "Aspiration pneumonia only", "Verminous tracheitis"],
                0,
                "Correct. Interstitial pneumonia primarily affects alveolar walls and septa.",
            ),
        ]

    if lower == "recognise and objectively describe pathological changes in tissues/organs":
        return [
            q(
                "Which feature belongs in an objective lesion description?",
                ["Size, shape, colour, distribution, and consistency", "The presumed cause before evidence", "The treatment plan only", "The owner's emotional response"],
                0,
                "Correct. Objective pathology description focuses on observable lesion features.",
            ),
            q(
                "Which term best describes a lesion affecting an entire organ evenly?",
                ["Diffuse", "Multifocal", "Pedunculated", "Contralateral"],
                0,
                "Correct. Diffuse describes widespread involvement throughout the organ.",
            ),
        ]

    if lower == "apply clinical reasoning to interpret the findings to conclude the nature of the pathological changes, the type of pneumonia present, and its cause or the most likely cause(s)":
        return [
            q(
                "Why is lesion distribution useful when reasoning through pneumonia cases?",
                ["Different pneumonia types tend to have characteristic distributions and lesion patterns", "Distribution never contributes to diagnosis", "Only bacterial culture matters", "It is only relevant in skin disease"],
                0,
                "Correct. Distribution helps distinguish bronchopneumonia, aspiration, embolic, and interstitial patterns.",
            ),
            q(
                "Which finding most supports aspiration pneumonia?",
                ["Cranioventral necrosuppurative pneumonia associated with inhaled material", "Diffuse renal cortical petechiation", "Focal myocardial fibrosis", "Chronic hoof overgrowth"],
                0,
                "Correct. Aspiration commonly causes cranioventral necrosuppurative inflammation linked to inhaled material.",
            ),
        ]

    if lower == "explain the clinical signs, diagnosis, treatment and prevention of the following causes of ovine chronic lung disease:; ovine pulmonary adenocarcinoma (opa) (jaagsiekte),; maedi-visna (m-v),; chronic suppurative pneumonia; caseous lymphadenitis (cla)":
        return [
            q(
                "Which disease is a contagious pulmonary neoplasia of sheep associated with jaagsiekte sheep retrovirus?",
                ["Ovine pulmonary adenocarcinoma", "Caseous lymphadenitis", "Tetanus", "Pulpy kidney"],
                0,
                "Correct. OPA is a contagious lung tumour linked to jaagsiekte sheep retrovirus.",
            ),
            q(
                "Which flock-level principle is important in controlling chronic infectious respiratory disease in sheep?",
                ["Identify affected animals and apply biosecurity or culling strategies where appropriate", "Treat all coughing sheep with anthelmintics only", "Ignore chronic cases because they are non-infectious", "Rely on thoracocentesis as the sole control measure"],
                0,
                "Correct. Control depends on recognising infectious risk and managing affected animals appropriately.",
            ),
        ]

    if lower == "identify the common differential diagnoses for ovine lower respiratory disease":
        return [
            q(
                "Which condition is a differential diagnosis for chronic lower respiratory disease in sheep?",
                ["Ovine pulmonary adenocarcinoma", "Footrot", "Pregnancy toxaemia without respiratory signs", "White line disease"],
                0,
                "Correct. OPA is an important differential for chronic lower respiratory disease in sheep.",
            ),
            q(
                "Which sign most strongly suggests lower rather than upper respiratory tract disease?",
                ["Increased respiratory effort with abnormal lung sounds on auscultation", "Stertor only from the nasal passages", "Nasal airflow obstruction alone with no lung findings", "Inability to chew due to jaw pain"],
                0,
                "Correct. Lower respiratory disease often produces abnormal pulmonary sounds and altered respiratory effort.",
            ),
        ]

    if lower == "identify the common differential diagnoses for ovine upper respiratory tract disease":
        return [
            q(
                "Which condition is an important differential for ovine upper respiratory tract disease?",
                ["Nasal bot infestation", "Bronchopneumonia", "Pulpy kidney", "Interdigital dermatitis"],
                0,
                "Correct. Upper respiratory disease differentials include conditions affecting the nasal passages and upper airways.",
            ),
            q(
                "Which clinical sign is more suggestive of upper than lower respiratory tract disease in sheep?",
                ["Stertor or upper airway noise", "Crackles on lung auscultation", "Exercise intolerance from anaemia", "Bounding digital pulses"],
                0,
                "Correct. Upper airway disease commonly produces noisy airflow such as stertor or stridor.",
            ),
        ]

    if "classes of drugs used in the management of cardiac diseases" in lower:
        return [
            q(
                "Which drug class is commonly used to treat congestive heart failure by promoting diuresis?",
                ["Loop diuretics", "Tetracyclines", "Corticosteroids", "Anthelmintics"],
                0,
                "Correct. Loop diuretics such as furosemide are key in management of congestive heart failure.",
            ),
            q(
                "Why are different cardiac drug classes used in different combinations?",
                ["They target different pathophysiological aspects of heart disease", "All cardiac diseases respond identically to one drug", "Drug choice is determined only by coat colour", "Cardiac drugs are interchangeable with no mechanistic difference"],
                0,
                "Correct. Different drugs address preload, afterload, contractility, rhythm, and neurohormonal effects.",
            ),
        ]

    if "radiological appearance of the heart" in lower or "cardiomegaly" in lower or "congestive heart failure" in lower and "radiograph" in lower:
        return [
            q(
                "Which radiographic change supports cardiomegaly on a thoracic radiograph?",
                ["Enlargement of the cardiac silhouette", "Gas-filled intestine in the pelvis", "Loss of corticomedullary distinction in the kidney", "Periosteal new bone on the femur"],
                0,
                "Correct. Enlargement of the cardiac silhouette is a core radiographic sign of cardiomegaly.",
            ),
            q(
                "Which thoracic radiographic finding is consistent with left-sided congestive heart failure?",
                ["Pulmonary oedema pattern", "Generalised osteopenia", "Large intestinal distension", "Tarsal sheath effusion"],
                0,
                "Correct. Pulmonary oedema is a classic thoracic radiographic sign of left-sided CHF.",
            ),
        ]

    if "classify heart murmurs" in lower or "murmur" in lower and "auscultation" in lower:
        return [
            q(
                "Which feature is used when classifying a heart murmur clinically?",
                ["Timing within the cardiac cycle", "Urine specific gravity", "Joint range of motion", "Body temperature alone"],
                0,
                "Correct. Murmurs are classified using features such as timing, location, and intensity.",
            ),
            q(
                "Why does accurate murmur characterisation matter?",
                ["It helps narrow the likely cardiac lesion and significance", "All murmurs have the same cause", "It replaces further diagnostics in every patient", "Murmur timing has no clinical value"],
                0,
                "Correct. Careful description helps guide differential diagnosis and work-up.",
            ),
        ]

    if "bradyarrhythmias" in lower:
        return [
            q(
                "Which arrhythmia is an important cause of pathologic bradycardia?",
                ["Atrioventricular block", "Sinus tachycardia", "Atrial fibrillation with rapid ventricular response", "Ventricular tachycardia"],
                0,
                "Correct. AV block is a classic cause of clinically significant bradycardia.",
            ),
            q(
                "Why can severe bradyarrhythmia cause weakness or collapse?",
                ["Cardiac output may fall if heart rate becomes too low", "Bradycardia always increases perfusion", "It only affects respiratory drive", "It improves cerebral blood flow automatically"],
                0,
                "Correct. Marked bradycardia can compromise cardiac output and perfusion.",
            ),
        ]

    if "cat with a suspected cardiomyopathy" in lower:
        return [
            q(
                "Which imaging modality is especially useful when assessing a cat with suspected cardiomyopathy?",
                ["Echocardiography", "Abdominal ultrasound only", "Dental radiography", "Skull CT only"],
                0,
                "Correct. Echocardiography is central to diagnosis of feline cardiomyopathy.",
            ),
            q(
                "Why does it matter whether a cat with cardiomyopathy has congestive heart failure?",
                ["It changes urgency, treatment priorities, and prognosis", "It only affects coat quality", "It has no effect on management", "Heart failure is irrelevant once cardiomyopathy is diagnosed"],
                0,
                "Correct. Presence of CHF changes management and prognosis substantially.",
            ),
        ]

    if "vaughan-williams" in lower or "antiarrhythmic" in title_lower or "arrhythmia" in lower and "drugs" in lower:
        return [
            q(
                "Which Vaughan-Williams class includes sodium channel blockers such as lidocaine?",
                ["Class I", "Class II", "Class III", "Class IV"],
                0,
                "Correct. Class I antiarrhythmics are sodium channel blockers.",
            ),
            q(
                "Which antiarrhythmic class primarily prolongs repolarisation by blocking potassium channels?",
                ["Class III", "Class I", "Class II", "Class IV"],
                0,
                "Correct. Class III agents mainly prolong repolarisation via potassium channel blockade.",
            ),
        ]

    if "differential diagnoses for fip" in lower or "diagnostic tests" in lower and "fip" in lower:
        return [
            q(
                "Which finding would support FIP as a differential rather than confirming it alone?",
                ["Compatible clinical signs together with supportive laboratory and imaging findings", "One normal temperature reading", "A negative parasite screen alone", "A healed skin wound"],
                0,
                "Correct. FIP diagnosis relies on integrating compatible findings rather than one isolated feature.",
            ),
            q(
                "Which sample type may provide supportive evidence for FIP in a cat with effusion?",
                ["Effusion analysis", "Synovial fluid from a normal joint", "Cerumen swab only", "Hair coat sample"],
                0,
                "Correct. Effusion analysis can provide important supportive evidence in suspected effusive FIP.",
            ),
        ]

    if "prevention and control of fcov infection and fip" in lower:
        return [
            q(
                "What management measure can help reduce feline coronavirus transmission in multi-cat environments?",
                ["Good litter tray hygiene and limiting overcrowding", "Sharing all litter trays without cleaning", "Keeping food bowls next to litter trays", "Avoiding isolation of clinically affected cats where indicated"],
                0,
                "Correct. Hygiene and reduced overcrowding help limit faecal-oral coronavirus spread.",
            ),
            q(
                "Why is prevention of FCoV spread important even though not every infected cat develops FIP?",
                ["FIP arises from FCoV infection, so reducing transmission reduces the pool of at-risk cats", "Every infected cat inevitably develops FIP", "FCoV is separate from FIP", "Transmission control only matters after a confirmed case dies"],
                0,
                "Correct. Reducing coronavirus transmission reduces the background risk of FIP developing.",
            ),
        ]

    if "different parts of a tooth" in lower or "surrounding structures" in lower:
        return [
            q(
                "Which structure covers the anatomical crown of a tooth?",
                ["Enamel", "Cementum", "Pulp", "Periodontal ligament"],
                0,
                "Correct. Enamel covers the crown of the tooth.",
            ),
            q(
                "Which structure anchors the tooth root to the alveolus?",
                ["Periodontal ligament", "Pulp cavity", "Gingival sulcus", "Dentine tubule"],
                0,
                "Correct. The periodontal ligament anchors the tooth within the alveolus.",
            ),
        ]

    if "nerve supply to the teeth" in lower or "nerve blocks" in lower or "maxillary and caudal mandibular nerve blocks" in lower:
        return [
            q(
                "The maxillary nerve block desensitises teeth in which arcade in small animals?",
                ["Upper dental arcade", "Lower incisors only", "All mandibular teeth only", "Only the tongue"],
                0,
                "Correct. Maxillary blocks target the upper arcade.",
            ),
            q(
                "What is a key reason to use a regional oral nerve block during dental procedures?",
                ["To improve analgesia and reduce the amount of general anaesthetic required", "To replace aseptic technique", "To eliminate the need for oral examination", "To harden enamel before extraction"],
                0,
                "Correct. Local blocks improve analgesia and can reduce anaesthetic requirements.",
            ),
        ]

    if "instruments used for dental examinations" in lower or "closed dental extraction" in lower or "open / surgical dental extraction" in lower or "subgingival curettage" in lower:
        return [
            q(
                "What is the main goal of a closed dental extraction?",
                ["Removal of the tooth while minimising trauma to surrounding tissues", "Removal of calculus only", "Creation of an open skin wound", "Measurement of periodontal probing depth only"],
                0,
                "Correct. Extraction technique aims to remove the tooth while limiting collateral trauma.",
            ),
            q(
                "Subgingival curettage is primarily directed at which site?",
                ["The diseased gingival sulcus or periodontal pocket", "The nasal cavity", "The corneal surface", "The medullary cavity of bone"],
                0,
                "Correct. Subgingival curettage targets diseased tissue in the gingival sulcus or pocket.",
            ),
        ]

    if "fractured tooth" in lower or "abrasion/attrition" in lower or "discoloured tooth" in lower:
        return [
            q(
                "Why is pulp exposure important in a fractured tooth?",
                ["It increases the risk of endodontic infection and tooth death", "It guarantees spontaneous healing with no treatment", "It only changes tooth colour", "It prevents pain sensation"],
                0,
                "Correct. Pulp exposure makes endodontic disease much more likely.",
            ),
            q(
                "A discoloured tooth is clinically important because it may indicate:",
                ["Previous pulp damage or necrosis", "Improved tooth vitality", "Normal replacement of enamel", "Only superficial plaque staining in every case"],
                0,
                "Correct. Tooth discolouration can reflect non-vital or previously injured pulp tissue.",
            ),
        ]

    if "deciduous and permanent teeth" in lower or "exfoliation times" in lower or "extraction of deciduous teeth" in lower or "malocclusions" in lower:
        return [
            q(
                "Why are persistent deciduous teeth clinically significant in small animals?",
                ["They can crowd permanent teeth and promote malocclusion or periodontal disease", "They always exfoliate harmlessly later", "They improve occlusion", "They prevent plaque accumulation"],
                0,
                "Correct. Retained deciduous teeth can disrupt normal eruption and occlusion.",
            ),
            q(
                "What is malocclusion in veterinary dentistry?",
                ["Abnormal alignment or occlusion of the teeth and jaws", "Normal replacement of deciduous teeth", "Any form of tooth discolouration", "Inflammation limited to the lip margin"],
                0,
                "Correct. Malocclusion refers to abnormal tooth or jaw alignment affecting occlusion.",
            ),
        ]

    if "tooth resorption" in lower:
        return [
            q(
                "Which species is classically affected by tooth resorption as a common dental disease?",
                ["Cat", "Horse only", "Cow only", "Rabbit only"],
                0,
                "Correct. Tooth resorption is especially common in cats.",
            ),
            q(
                "Why are dental radiographs important when managing feline tooth resorption?",
                ["They help classify the lesion and guide whether extraction strategy is appropriate", "They are only cosmetic", "They replace oral examination entirely", "They cannot show changes below the gingiva"],
                0,
                "Correct. Radiography helps classify resorptive lesions and plan treatment.",
            ),
        ]

    if "describe gross changes affecting organs in the urinary system" in lower or "gross morphological changes" in lower:
        return [
            q(
                "Multiple pale wedge-shaped lesions in the renal cortex are most consistent with which process?",
                ["Renal infarction", "Hydronephrosis only", "Glomerular hyperfiltration", "Simple cystitis"],
                0,
                "Correct. Pale wedge-shaped cortical lesions are classic for infarction.",
            ),
            q(
                "Why should gross urinary lesions be correlated with microscopy where available?",
                ["Microscopy helps confirm the nature and stage of tissue injury underlying the gross appearance", "Gross and microscopic changes are entirely separate", "Microscopy only matters in neoplasia", "Microscopy replaces the need for a differential diagnosis"],
                0,
                "Correct. Correlating gross and microscopic pathology improves diagnostic accuracy.",
            ),
        ]

    if "fine needle aspirate" in lower:
        return [
            q(
                "What is the main purpose of a fine needle aspirate procedure?",
                ["To obtain a cytology sample from a lesion or swelling", "To close a skin wound", "To polish a tooth surface", "To remove dental calculus"],
                0,
                "Correct. Fine needle aspiration is used to collect cells for cytological evaluation.",
            ),
            q(
                "Which sample characteristic is most desirable in a fine needle aspirate?",
                ["Adequate cellular material with minimal blood contamination", "Only blood with no cells", "A full-thickness tissue core", "A sterile urine pellet"],
                0,
                "Correct. A useful FNA sample contains representative cells without excessive blood.",
            ),
        ]

    if "safe stab incision" in lower:
        return [
            q(
                "What is a key aim when making a stab incision for drainage?",
                ["Create an opening while minimising damage to nearby structures", "Make the incision as long as possible by default", "Avoid clipping or preparing the skin", "Use the incision instead of anatomical planning"],
                0,
                "Correct. Even simple incisions require controlled technique and anatomical awareness.",
            ),
            q(
                "Why should the intended direction and depth of a stab incision be planned carefully?",
                ["To avoid inadvertent damage to underlying structures", "Because skin tension never matters", "Because stab incisions cannot drain wounds", "To increase dead space"],
                0,
                "Correct. Anatomical planning reduces avoidable trauma.",
            ),
        ]

    if "dental scaling" in lower or "polishing" in lower or "charting" in lower:
        return [
            q(
                "What is the purpose of polishing after dental scaling?",
                ["To smooth the tooth surface and reduce plaque re-adhesion", "To dissolve subgingival calculus chemically", "To replace the oral examination", "To extract loose teeth"],
                0,
                "Correct. Polishing is used after scaling to reduce surface roughness.",
            ),
            q(
                "Why is dental charting important during an oral examination?",
                ["It records findings systematically and guides treatment planning", "It replaces radiography in every case", "It is only needed after extraction", "It is used only in horses"],
                0,
                "Correct. Charting creates a structured record of oral findings and planned care.",
            ),
        ]

    if "appropriate equipment to perform dental examination" in lower or "ergonomic oral examination" in lower:
        return [
            q(
                "Which principle best improves safety during dental examination and treatment?",
                ["Using appropriate lighting, instrumentation, and operator positioning", "Working without visualisation", "Avoiding all mouth-opening devices", "Holding the patient in a way that prevents access"],
                0,
                "Correct. Good equipment and positioning improve safety and technique.",
            ),
            q(
                "Why does operator and patient positioning matter during oral procedures?",
                ["It improves access, visibility, and control while reducing fatigue and accidental trauma", "It only matters for radiography", "It has no effect on procedural accuracy", "It replaces instrument choice"],
                0,
                "Correct. Ergonomics matter for both safety and performance.",
            ),
        ]

    if "pericarditis is classified" in lower:
        return [
            q(
                "Which term classifies pericarditis by the type of exudate present?",
                ["Fibrinous", "Congenital", "Restrictive", "Hypertrophic"],
                0,
                "Correct. Pericarditis can be classified morphologically, for example as fibrinous or suppurative.",
            ),
            q(
                "What is an important functional consequence of clinically significant pericarditis?",
                ["Impaired cardiac filling", "Increased urine concentration", "Improved ventricular compliance", "Enhanced pulmonary ventilation"],
                0,
                "Correct. Pericardial disease can restrict filling and compromise cardiac output.",
            ),
        ]

    if "types of pericardial effusions" in lower:
        return [
            q(
                "Which type of pericardial effusion is most associated with bleeding into the pericardial sac?",
                ["Haemorrhagic effusion", "Chylous effusion", "Transudate only", "Gas effusion"],
                0,
                "Correct. Haemorrhagic effusion indicates blood within the pericardial sac.",
            ),
            q(
                "Why do clinically important pericardial effusions cause cardiovascular compromise?",
                ["They restrict diastolic filling of the heart", "They increase alveolar ventilation directly", "They stimulate erythropoiesis", "They improve stroke volume by compression"],
                0,
                "Correct. Fluid under pressure around the heart impairs filling.",
            ),
        ]

    if "neoplasms that are most often associated with pericardial effusions" in lower:
        return [
            q(
                "Which tumour is classically associated with haemorrhagic pericardial effusion in dogs?",
                ["Haemangiosarcoma", "Lipoma", "Papilloma", "Fibroma of skin"],
                0,
                "Correct. Haemangiosarcoma is a classic cause of haemorrhagic pericardial effusion in dogs.",
            ),
            q(
                "A heart-base mass causing pericardial effusion in a dog is commonly of which cell type origin?",
                ["Chemodectoma/paraganglioma", "Keratinocyte", "Hepatocyte", "Osteoclast"],
                0,
                "Correct. Heart-base tumours associated with pericardial effusion often arise from chemoreceptor tissue.",
            ),
        ]

    if "cardiac tamponade" in lower:
        return [
            q(
                "What is the key haemodynamic problem in cardiac tamponade?",
                ["Reduced venous return and impaired ventricular filling", "Excessive ventricular emptying from low afterload", "Primary bronchoconstriction", "Increased glomerular filtration rate"],
                0,
                "Correct. Tamponade compromises filling by raising pericardial pressure.",
            ),
            q(
                "Which clinical consequence may follow untreated cardiac tamponade?",
                ["Obstructive shock and heart failure", "Polycythaemia from splenic contraction only", "Improved stroke volume", "Immediate resolution with exercise"],
                0,
                "Correct. Tamponade can lead to severe circulatory compromise and heart failure.",
            ),
        ]

    if "primary cardiomyopathy" in lower:
        return [
            q(
                "Which primary cardiomyopathy is classically associated with cats?",
                ["Hypertrophic cardiomyopathy", "Dilated cardiomyopathy from taurine deficiency in every cat", "Endocarditis", "Pericarditis"],
                0,
                "Correct. Hypertrophic cardiomyopathy is a classic primary cardiomyopathy of cats.",
            ),
            q(
                "What is a common functional consequence of dilated cardiomyopathy?",
                ["Reduced systolic contractility", "Marked improvement in filling without dilation", "Primary upper airway obstruction", "Excessive coagulation only"],
                0,
                "Correct. Dilated cardiomyopathy is characterised by poor systolic function.",
            ),
        ]

    if "prioritised differential diagnosis list" in lower:
        return [
            q(
                "When creating a prioritised differential diagnosis list, which cases should usually be considered near the top even if not most common?",
                ["Conditions that are life-threatening or urgently actionable", "Only the rarest conditions imaginable", "Only congenital disorders", "Only diseases that match one sign exactly"],
                0,
                "Correct. Urgent and dangerous conditions need early consideration.",
            ),
            q(
                "What should be used to prioritise differentials in a real case?",
                ["Signalment, history, examination findings, and problem list", "The week number of the teaching block", "Only the owner's preferred diagnosis", "Only the last case seen in practice"],
                0,
                "Correct. Prioritisation depends on the specific clinical information available.",
            ),
        ]

    if "costs, benefits, limitations, uncertainties" in lower:
        return [
            q(
                "What is essential when discussing a diagnostic or treatment option with an owner?",
                ["Explain realistic benefits, limits, risks, and likely commitments of care", "Describe only the preferred option and omit alternatives", "Promise a guaranteed outcome", "Avoid discussing uncertainty"],
                0,
                "Correct. Informed decision-making depends on balanced discussion of options and limitations.",
            ),
            q(
                "Why should uncertainty be included in case discussions with owners?",
                ["It affects decision-making, consent, and expectations", "It always undermines owner trust", "It is irrelevant unless the case is legal", "It should only be discussed after treatment fails"],
                0,
                "Correct. Uncertainty is part of honest and informed case management.",
            ),
        ]

    if "ambiguity or uncertainty" in lower:
        return [
            q(
                "What is a professionally appropriate response when there is genuine diagnostic uncertainty?",
                ["Acknowledge uncertainty and adapt the plan as evidence evolves", "Pretend certainty to reassure the client", "Stop collecting information", "Exclude all differentials except one immediately"],
                0,
                "Correct. Good clinical reasoning includes explicit and constructive management of uncertainty.",
            ),
            q(
                "Tolerance of uncertainty is most useful because:",
                ["Many real cases require decisions before a final diagnosis is confirmed", "Uncertainty means the examination was unnecessary", "It removes the need for communication", "It applies only to referral cases"],
                0,
                "Correct. Veterinary decisions often need to be made before complete certainty is available.",
            ),
        ]

    if "anaesthetic risk in horses" in lower or ("field" in title_lower and "anaesthesia" in title_lower):
        return [
            q(
                "Why is recovery considered a particularly high-risk period in equine general anaesthesia?",
                ["The horse may attempt to stand before full coordination has returned", "Recovery is always smoother than induction", "Airway obstruction cannot occur during recovery", "Large body size reduces injury risk"],
                0,
                "Correct. Recovery is hazardous because large animals may rise while still unstable.",
            ),
            q(
                "Which factor increases anaesthetic risk in horses managed in the field?",
                ["Less controlled environment and more limited equipment support", "Guaranteed better monitoring than in hospital", "No need for contingency planning", "No legal considerations for drug use"],
                0,
                "Correct. Field anaesthesia brings environmental and logistical constraints.",
            ),
        ]

    if "legal aspects of drug administration to horses" in lower:
        return [
            q(
                "Why is the horse's intended status for the food chain important before drug administration?",
                ["It affects which medicines may legally be used and what records are required", "It determines the horse's heart rate", "It changes the anatomy of the jugular vein", "It prevents the need for owner consent"],
                0,
                "Correct. Food-chain status affects legal prescribing and documentation.",
            ),
            q(
                "Which document is commonly relevant when considering medicines not specifically authorised for horses in some jurisdictions?",
                ["The cascade", "Kennel Club breed standard", "Body condition chart", "ECG trace"],
                0,
                "Correct. The cascade is central to lawful prescribing decisions where direct authorisation is lacking.",
            ),
        ]

    if "prepare a horse for sedation" in lower:
        return [
            q(
                "What is an important preparation step before sedating a horse in the field?",
                ["Assess temperament, environment, and planned restraint before giving drugs", "Sedate first and identify the patient afterwards", "Avoid planning for recovery or handling", "Withhold all monitoring because the procedure is short"],
                0,
                "Correct. Safe sedation requires planning around horse, handler, and environment.",
            ),
            q(
                "Why should the environment be considered carefully before equine sedation?",
                ["Poor footing and confined spaces can increase risk to horse and handlers", "Environment does not affect sedation safety", "Only the horse's age matters", "Sedation removes the need for physical restraint planning"],
                0,
                "Correct. Environment is a major safety factor in equine sedation.",
            ),
        ]

    if "marketing authorisations for administration to horses for sedation" in lower:
        return [
            q(
                "Which class of drugs is commonly used for standing sedation in horses?",
                ["Alpha-2 adrenoceptor agonists", "Loop diuretics", "Azole antifungals", "NSAIDs alone"],
                0,
                "Correct. Alpha-2 agonists are widely used for equine sedation.",
            ),
            q(
                "A major pharmacodynamic effect of alpha-2 agonists in horses is:",
                ["Sedation with dose-related cardiovascular depression", "Bronchodilation with no cardiovascular effects", "General anaesthesia after any oral dose", "Primary stimulation of gut motility"],
                0,
                "Correct. These agents cause sedation but also important cardiovascular effects.",
            ),
        ]

    if "hoof" in lower and "histological" in lower:
        return [
            q(
                "Which hoof layer forms the lamellar interface that interdigitates with the dermal laminae?",
                ["Stratum internum", "Stratum externum", "Coronary cushion", "Digital annular ligament"],
                0,
                "Correct. The stratum internum forms the lamellar portion of the hoof wall.",
            ),
            q(
                "Why are the lamellae functionally important in the equine foot?",
                ["They suspend the distal phalanx within the hoof capsule", "They generate synovial fluid for the coffin joint", "They are the main elastic tendon of the limb", "They replace the digital cushion during stance"],
                0,
                "Correct. The lamellae are critical for suspending the distal phalanx.",
            ),
        ]

    if "normal growth rate" in lower and "equine hoof" in lower:
        return [
            q(
                "Why is normal hoof growth rate clinically important when assessing hoof conformation?",
                ["It helps interpret wall distortions, trimming intervals, and chronicity of lesions", "It determines only heart rate", "It is irrelevant once the horse is shod", "It can be ignored if the frog looks normal"],
                0,
                "Correct. Growth rate informs hoof balance and the likely duration of problems.",
            ),
            q(
                "Poor hoof conformation most directly alters which aspect of limb function?",
                ["Load distribution through the foot", "Pulmonary ventilation", "Renal concentrating ability", "Uterine tone"],
                0,
                "Correct. Hoof form influences weight-bearing and force distribution.",
            ),
        ]

    if "hazard and risk" in lower:
        return [
            q(
                "What is the difference between a hazard and a risk?",
                ["A hazard is a source of potential harm, whereas risk reflects the likelihood and severity of harm occurring", "A hazard is always minor and a risk is always major", "They are legal synonyms with no practical difference", "A risk is the equipment and a hazard is the patient"],
                0,
                "Correct. Hazard and risk are related but distinct concepts.",
            ),
            q(
                "Why does identifying a hazard not by itself complete a risk assessment?",
                ["You must also consider exposure, likelihood, severity, and control measures", "Because hazards are only relevant in laboratories", "Because risk assessment ignores severity", "Because hazards cannot be controlled"],
                0,
                "Correct. Risk assessment goes beyond naming the hazard.",
            ),
        ]

    if "risk assessments are used" in lower or "5-step method" in lower:
        return [
            q(
                "What is the purpose of a risk assessment in veterinary practice?",
                ["To identify hazards, evaluate risk, and decide suitable control measures", "To avoid all clinical work", "To replace incident reporting", "To assign blame after accidents"],
                0,
                "Correct. Risk assessment is used to reduce preventable harm.",
            ),
            q(
                "In a 5-step risk assessment, what should happen after hazards are identified?",
                ["Evaluate who may be harmed and how, then assess controls", "Skip directly to filing paperwork", "Assume existing controls are always sufficient", "Remove all animals from the premises"],
                0,
                "Correct. Identifying who is at risk and how is a key next step.",
            ),
        ]

    if "animal by-products" in title_lower or "animal by-products" in lower:
        return [
            q(
                "Why are animal by-products categorised in legislation?",
                ["Different categories carry different public and animal health risks and disposal rules", "Only to estimate carcass weight", "To classify animals by breed", "To replace disease surveillance"],
                0,
                "Correct. Categories exist because different materials pose different risks.",
            ),
            q(
                "Which category of animal by-product generally carries the highest risk under ABP legislation?",
                ["Category 1", "Category 2", "Category 3", "None; all categories are treated the same"],
                0,
                "Correct. Category 1 material is the highest-risk category.",
            ),
        ]

    if "neurological examination" in lower and "steps" in lower:
        return [
            q(
                "Which sequence best reflects a logical neurological examination?",
                ["Observation, gait/posture, postural reactions, spinal reflexes, cranial nerves, palpation", "Cranial nerves only followed by discharge", "Urinalysis before observation", "Sedation before any assessment in every patient"],
                0,
                "Correct. A structured neurological exam proceeds through observation and localisation tests systematically.",
            ),
            q(
                "Why is it useful to assess mentation and gait before detailed hands-on testing?",
                ["These early findings help localise disease and guide the rest of the examination", "They sit outside neurological localisation", "They can only be assessed after sedation", "They replace cranial nerve examination completely"],
                0,
                "Correct. Early observation provides key localisation clues.",
            ),
        ]

    if "cranial nerve responses" in lower:
        return [
            q(
                "Which cranial nerve is most directly assessed when checking the menace response efferent pathway?",
                ["Facial nerve (CN VII)", "Olfactory nerve (CN I)", "Hypoglossal nerve (CN XII)", "Vagus nerve (CN X)"],
                0,
                "Correct. The facial nerve mediates eyelid closure in the menace response.",
            ),
            q(
                "A normal pupillary light reflex requires intact optic nerve input and which efferent cranial nerve?",
                ["Oculomotor nerve (CN III)", "Trigeminal nerve (CN V)", "Accessory nerve (CN XI)", "Vestibulocochlear nerve (CN VIII)"],
                0,
                "Correct. CN III provides the parasympathetic efferent limb for pupillary constriction.",
            ),
        ]

    if "poisoning" in title_lower or "poisoning" in lower:
        return [
            q(
                "Which feature would make poisoning an important differential diagnosis?",
                ["Sudden onset of compatible clinical signs with potential access to a toxin", "A stable chronic orthopaedic lameness unchanged for years", "A congenital heart murmur in a newborn", "A normal clinical examination and no possible exposure"],
                0,
                "Correct. Sudden compatible signs plus exposure risk should prompt toxicology as a differential.",
            ),
            q(
                "What is the first principle when treating a suspected poisoning case?",
                ["Stabilise the patient and prevent further exposure where possible", "Induce emesis in every case immediately", "Delay all treatment until toxicology confirmation returns", "Assume all species respond to toxins identically"],
                0,
                "Correct. Stabilisation and limiting further exposure are core principles.",
            ),
        ]

    if "antiprotozo" in title_lower or "protozo" in lower:
        return [
            q(
                "Sulphonamides affect protozoa primarily by interfering with which pathway?",
                ["Folate metabolism", "Beta-oxidation only", "Calcium channels in muscle", "Cell wall peptidoglycan synthesis"],
                0,
                "Correct. Sulphonamides act by disrupting folate-related metabolism.",
            ),
            q(
                "Why are some antiprotozoals described as largely prophylactic in practical use?",
                ["They are often used to limit development or spread of infection rather than reverse advanced disease alone", "They work only after death of the host", "They are ineffective against all protozoa", "They are used only for analgesia"],
                0,
                "Correct. Some are especially valuable in prevention or early control programmes.",
            ),
        ]

    if "responsible bodies for h+s" in lower or ("health and safety 3" in title_lower):
        return [
            q(
                "Which UK body is a key national regulator for workplace health and safety?",
                ["Health and Safety Executive", "British Equine Veterinary Association only", "General Dental Council", "DVLA"],
                0,
                "Correct. The HSE is a central UK regulator for workplace health and safety.",
            ),
            q(
                "Why is health and safety management important in veterinary practice?",
                ["It reduces preventable harm to staff, clients, and patients", "It only matters after prosecution", "It sits outside clinical work", "It removes the need for incident review"],
                0,
                "Correct. Good H&S management reduces preventable harm and improves safety culture.",
            ),
        ]

    if "vascular disorders" in title_lower:
        return [
            q(
                "What is the difference between a thrombus and an embolus?",
                ["A thrombus forms in situ, whereas an embolus travels from one site to another", "A thrombus is always gaseous and an embolus is always solid", "They are two names for the same lesion", "A thrombus occurs only in veins and an embolus only in arteries"],
                0,
                "Correct. Thrombi form locally; emboli travel through the circulation.",
            ),
            q(
                "Which vascular disorder most directly causes increased tissue fluid accumulation due to leakage from vessels?",
                ["Oedema", "Atrophy", "Metaplasia", "Hyperplasia"],
                0,
                "Correct. Oedema is abnormal accumulation of fluid in tissues.",
            ),
        ]

    if "types of tumours" in lower:
        return [
            q(
                "Which tumour type arises from mesenchymal tissue?",
                ["Sarcoma", "Carcinoma", "Papilloma only", "Adenoma of epithelium only"],
                0,
                "Correct. Sarcomas arise from mesenchymal tissues.",
            ),
            q(
                "Which broad tumour category arises from epithelial tissue?",
                ["Carcinoma", "Sarcoma", "Lymphoma only", "Fibroma of tendon sheath only"],
                0,
                "Correct. Carcinomas are malignant tumours of epithelial origin.",
            ),
        ]

    if "full clinical examination may be performed in cattle" in lower or "logical approach to clinical examination of cattle" in lower:
        return [
            q(
                "Why might a focused rather than exhaustive clinical examination be used in cattle practice?",
                ["Time, handling, herd context, and the presenting problem often shape a pragmatic targeted examination", "Because systematic examination is never useful in cattle", "Because cattle cannot be examined safely", "Because laboratory tests replace examination entirely"],
                0,
                "Correct. A focused examination is often used for practical and clinical reasons.",
            ),
            q(
                "Which parameter falls within a routine basic clinical examination of cattle?",
                ["Rectal temperature", "Schirmer tear test only", "Intraocular pressure only", "Dental charting only"],
                0,
                "Correct. Rectal temperature is a standard part of cattle examination.",
            ),
        ]

    if "sulphonamides and trimethoprim" in lower or "fluoroquinolones" in lower or "metronidazole" in lower or ("resistance" in lower and "antibacterial" in title_lower):
        return [
            q(
                "Sulphonamides and trimethoprim inhibit bacterial growth by targeting which pathway?",
                ["Folate synthesis", "Cell membrane sterols", "Microtubule assembly", "DNA transcription in host cells only"],
                0,
                "Correct. These drugs target sequential steps in bacterial folate synthesis.",
            ),
            q(
                "Fluoroquinolones exert their antibacterial effect mainly by targeting:",
                ["DNA gyrase and topoisomerase", "Cell wall peptidoglycan cross-linking", "Fungal ergosterol synthesis", "Cyclooxygenase enzymes"],
                0,
                "Correct. Fluoroquinolones act on bacterial DNA replication enzymes.",
            ),
        ]

    if "salmonella" in lower or "egg" in title_lower:
        return [
            q(
                "Why is monitoring laying flocks for Salmonella important in egg hygiene?",
                ["To reduce foodborne public health risk", "To improve shell colour only", "To predict exact egg weight", "To replace all biosecurity measures"],
                0,
                "Correct. Salmonella control is central to public health in egg production.",
            ),
            q(
                "Which is an important on-farm biosecurity measure for egg production systems?",
                ["Control of rodent and wildlife access", "Shared unclean equipment between sheds", "Ignoring visitor hygiene", "Mixing age groups without control"],
                0,
                "Correct. Pest control and biosecurity reduce infection risk.",
            ),
        ]

    if "ectoparasiticides" in title_lower or "flea" in lower or "mites" in lower:
        return [
            q(
                "Imidacloprid belongs to which major ectoparasiticide mechanism class?",
                ["Nicotinic acetylcholine receptor agonist/neonicotinoid", "Microtubule inhibitor", "Beta-lactam", "Cyclooxygenase inhibitor"],
                0,
                "Correct. Imidacloprid is a neonicotinoid acting at nicotinic receptors.",
            ),
            q(
                "Why must species be considered carefully when choosing an ectoparasiticide?",
                ["Drug safety and permitted use differ between species", "All ectoparasiticides are equally safe in all animals", "Cats and dogs metabolise all agents identically", "Species never affect dosing decisions"],
                0,
                "Correct. Species differences are crucial for both efficacy and safety.",
            ),
        ]

    if "anthelmintics" in title_lower or "helminth" in lower:
        return [
            q(
                "Which property would be desirable in an ideal anthelmintic?",
                ["High efficacy against the target parasite with an adequate safety margin", "Rapid resistance selection by design", "No relevance of withdrawal periods", "Guaranteed activity against every parasite at every stage"],
                0,
                "Correct. The ideal drug is effective, safe, and practical to use.",
            ),
            q(
                "Why is targeted parasite control preferred over indiscriminate blanket treatment in many systems?",
                ["It helps slow selection for anthelmintic resistance", "It guarantees all parasites are eradicated permanently", "It removes the need for diagnosis or monitoring", "It prevents the need to identify parasite species"],
                0,
                "Correct. More targeted use is part of resistance management.",
            ),
        ]

    if "dentistry" in title_lower or "dental" in title_lower:
        return [
            q(
                "Which step is essential before dental extraction or treatment planning?",
                ["A systematic oral examination and charting", "Skipping charting to save time", "Using only external skull palpation", "Avoiding instrumentation of the oral cavity"],
                0,
                "Correct. Systematic examination and charting are core to dental treatment planning.",
            ),
            q(
                "What is the purpose of polishing after scaling a tooth surface?",
                ["To smooth the surface and reduce plaque re-adhesion", "To replace scaling entirely", "To dissolve enamel", "To create rougher retention surfaces"],
                0,
                "Correct. Polishing smooths the surface after scaling.",
            ),
        ]

    if ("cardiology" in title_lower or "cardiac" in lower or "heart" in lower) and "antiarrhythmic" not in title_lower:
        return [
            q(
                "Which finding is most consistent with pericardial effusion causing cardiac tamponade?",
                ["Reduced ventricular filling with signs of low cardiac output", "Increased preload with bounding pulses", "Immediate systemic hypertension only", "Pure upper motor neuron ataxia"],
                0,
                "Correct. Tamponade impairs cardiac filling and output.",
            ),
            q(
                "Which imaging modality is especially useful to confirm pericardial effusion in a cardiac patient?",
                ["Echocardiography", "Barium swallow", "Abdominal CT only", "Dental radiography"],
                0,
                "Correct. Echocardiography is key for assessing pericardial fluid and cardiac structure.",
            ),
        ]

    if "mental wellbeing" in title_lower:
        return [
            q(
                "Which response best supports a colleague showing early signs of burnout or distress?",
                ["Encourage support-seeking and practical early intervention", "Tell them to ignore it and work through it", "Publicly criticise their coping", "Assume it is always a disciplinary problem"],
                0,
                "Correct. Early supportive intervention is appropriate.",
            ),
            q(
                "Why is recognising deteriorating wellbeing early in clinical training important?",
                ["It allows earlier support before problems escalate", "It guarantees the problem is minor", "It removes the need for professional help", "It is only relevant after graduation"],
                0,
                "Correct. Early recognition supports earlier and more effective help.",
            ),
        ]

    if "feedback in the clinical environment" in title_lower:
        return [
            q(
                "What makes feedback most useful in a clinical learning environment?",
                ["Specific, timely, and actionable comments linked to observed performance", "Only general praise with no examples", "Feedback given months later with no context", "Feedback that focuses only on personality"],
                0,
                "Correct. Useful feedback is specific, timely, and actionable.",
            ),
            q(
                "What is a good first step if you want more feedback during placements?",
                ["Actively ask for targeted feedback on a defined task", "Wait passively and hope it appears", "Avoid discussing mistakes", "Only ask after final exams"],
                0,
                "Correct. Targeted requests usually make feedback easier to give and use.",
            ),
        ]

    if "planning your career" in title_lower:
        return [
            q(
                "What usually strengthens a veterinary application most effectively?",
                ["Clear examples showing relevant skills and reflection on experience", "Listing modules without examples", "Submitting a generic statement to every role", "Ignoring the employer's specification"],
                0,
                "Correct. Strong applications use concrete examples and reflection.",
            ),
            q(
                "Why should a covering letter or application be tailored to the role?",
                ["It shows how your experience matches that specific position", "It is only cosmetic and makes no difference", "It removes the need for CV accuracy", "It should avoid all mention of the practice"],
                0,
                "Correct. Tailoring demonstrates relevance and motivation.",
            ),
        ]

    if "equality, diversity and inclusion" in title_lower or "gdpr" in title_lower:
        return [
            q(
                "Which action best reflects good inclusive professional practice?",
                ["Using respectful communication and avoiding unnecessary assumptions about colleagues or clients", "Applying the same stereotype to every client group", "Ignoring access barriers", "Sharing confidential data casually"],
                0,
                "Correct. Inclusive practice depends on respectful, thoughtful communication.",
            ),
            q(
                "Under GDPR, personal data should be handled according to which principle?",
                ["Only use and share it lawfully and for appropriate purposes", "Share it freely if it is clinically interesting", "Keep it indefinitely without reason", "Ignore owner requests about how data are used"],
                0,
                "Correct. Data protection requires lawful and appropriate handling of personal information.",
            ),
        ]

    if "clinical reasoning case" in title_lower or "the condemned cow" in title_lower or "the poorly kitten" in title_lower:
        return [
            q(
                "What is the value of a prioritised differential diagnosis list in a complex case?",
                ["It helps focus investigation and management on the most likely or most important causes first", "It guarantees one diagnosis immediately", "It removes the need for uncertainty", "It is only useful after necropsy"],
                0,
                "Correct. Prioritising differentials guides efficient and safe decision-making.",
            ),
            q(
                "How should uncertainty usually be handled in clinical reasoning?",
                ["Acknowledge it explicitly and adapt plans as more information becomes available", "Hide it and pretend certainty", "Delay all action until certainty is absolute", "Ignore client constraints and context"],
                0,
                "Correct. Good clinical reasoning includes working constructively with uncertainty.",
            ),
        ]

    if "management of the breeding mare and foal" in title_lower or "bovine reproduction" in title_lower or "sheep reproduction" in title_lower:
        return [
            q(
                "Why is timing relative to the oestrous cycle important in reproductive examination?",
                ["Normal findings vary with cycle stage and affect interpretation", "Cycle stage has no effect on examination findings", "It matters only in bulls", "It affects only hoof growth"],
                0,
                "Correct. Reproductive findings depend strongly on cycle stage.",
            ),
            q(
                "What is a key use of ultrasonography in fertility work?",
                ["Assessment of reproductive structures such as follicles, uterus, or pregnancy", "Measurement of cardiac output only", "Replacement of all clinical examination", "Detection of orthopaedic instability"],
                0,
                "Correct. Ultrasound is a major reproductive diagnostic tool.",
            ),
        ]

    if "wellbeing" in title_lower or "stress" in title_lower:
        return [
            q(
                "Which action is most likely to reduce patient stress during a consultation?",
                ["Minimising triggers and allowing the animal time to acclimatise", "Forcing immediate close restraint without preparation", "Using a noisy crowded waiting area", "Ignoring species-specific stress signals"],
                0,
                "Correct. Reducing stressors improves handling and welfare.",
            ),
            q(
                "Why is recognising early stress behaviour important in companion animals?",
                ["It allows handling to be adjusted before fear escalates", "It has no effect on safety or welfare", "Only aggressive behaviour matters", "Stress signals are relevant only at home"],
                0,
                "Correct. Early recognition supports safer, lower-stress care.",
            ),
        ]

    if "cpcr" in title_lower:
        return [
            q(
                "During CPCR, what is the primary aim of chest compressions?",
                ["Generate forward blood flow to vital organs", "Increase body temperature", "Induce voluntary breathing immediately", "Replace the need for airway assessment"],
                0,
                "Correct. Chest compressions aim to maintain perfusion during arrest.",
            ),
            q(
                "Why are clearly allocated roles important during a resuscitation attempt?",
                ["They improve coordination and reduce delays in key interventions", "They are only useful after return of spontaneous circulation", "They remove the need for monitoring", "They matter only in human medicine"],
                0,
                "Correct. Role allocation improves CPR team performance.",
            ),
        ]

    subject = ilo if len(ilo) < 120 else title
    return [
        q(
            f"Which option is most directly relevant to '{subject}'?",
            [subject, "An unrelated topic from a different body system", "A random legal term with no clinical link", "A musculoskeletal lesion unrelated to the session"],
            0,
            "Correct. The best answer is the one directly tied to the stated learning objective.",
        ),
        q(
            f"Which fact would be most useful when answering a question on '{subject}'?",
            [f"A specific feature, mechanism, or indication directly linked to {subject}", "A fact from an unrelated block", "Only the week number", "Only the content type label"],
            0,
            "Correct. Good revision questions should test the actual content of the ILO.",
        ),
    ]


def main():
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    replaced = 0
    for item in items:
        desired = make_quiz(item)
        if bad_quiz(item) or item.get("title") in FORCE_REFRESH_TITLES:
            item["quiz"] = desired
            replaced += 1

    DATA_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    DATA_JS.write_text("window.ILOS_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"replaced {replaced}")


if __name__ == "__main__":
    main()
