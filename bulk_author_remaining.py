import json
import re
from pathlib import Path


ROOT = Path(r"C:\Users\jamie\Documents\New project")
MISSING_PATH = ROOT / "quiz-bank-missing.txt"
OUTPUT_PATH = ROOT / "ilo-quiz-bank-04.json"


def clean(text: str) -> str:
    replacements = {
        "â€™": "'",
        "â€˜": "'",
        "â€œ": '"',
        "â€": '"',
        "â€“": "-",
        "â€”": "-",
        "â€¢": "•",
        "âš«": "•",
        "â€‹": "",
        "Ã¢â‚¬Ëœ": "'",
        "Ã¢â‚¬â„¢": "'",
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return re.sub(r"\s+", " ", text).strip()


def parse_missing():
    rows = []
    for line in MISSING_PATH.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(?P<week>[^\]]+)\] \[(?P<ctype>[^\]]+)\] (?P<title>.+?) -> (?P<ilo>.+)$", line)
        if not m:
            continue
        rows.append(
            {
                "week": clean(m.group("week")),
                "contentType": clean(m.group("ctype")),
                "title": clean(m.group("title")),
                "ilo": clean(m.group("ilo")),
            }
        )
    return rows


def q(prompt, options, correct=0, feedback=None):
    return {
        "prompt": prompt,
        "options": options,
        "correctIndex": correct,
        "correctFeedback": feedback or f"Correct. {options[correct]} is the best answer here.",
    }


def pair(*args):
    return [q(*args[:4]), q(*args[4:8])]


def repeated_reasoning(ilo):
    t = ilo.lower()
    if "problem list" in t:
        return pair(
            "What is the main purpose of a clinical problem list?",
            [
                "To organise abnormalities so differentials and plans can be prioritised",
                "To record only confirmed diagnoses",
                "To replace the physical examination",
                "To avoid reassessment",
            ],
            0,
            "Correct. A problem list structures the case and supports clinical reasoning.",
            "How should a problem list be handled as new information appears?",
            [
                "It should be refined and updated as the case develops",
                "It should never be changed once written",
                "It should only include laboratory data",
                "It should be discarded after the history",
            ],
            0,
            "Correct. Problem lists are dynamic and should evolve with the case.",
        )
    if "differential diagnosis list" in t:
        return pair(
            "How should differential diagnoses ideally be organised?",
            [
                "By probability, urgency, and fit with the evidence",
                "Alphabetically only",
                "By the cost of treatment only",
                "By breed popularity",
            ],
            0,
            "Correct. Good differentials are prioritised using evidence and context.",
            "Why should client and patient context affect care options?",
            [
                "Because realistic plans must fit the patient and owner circumstances",
                "Because context is irrelevant once disease is suspected",
                "Because only the most expensive option is acceptable",
                "Because context only matters after referral",
            ],
            0,
            "Correct. Practical, ethical planning depends on clinical context.",
        )
    if "independent learner" in t or "part of a team" in t:
        return pair(
            "When a case raises unfamiliar problems, what is the best professional response?",
            [
                "Use reliable sources and collaborate effectively while continuing structured reasoning",
                "Guess based on confidence alone",
                "Avoid asking colleagues for help",
                "Stop updating the plan once treatment starts",
            ],
            0,
            "Correct. Evidence-informed teamwork is the right response.",
            "Why is teamworking important in case-based learning and clinical care?",
            [
                "It improves prioritisation, information gathering, and decision-making",
                "It removes the need for leadership",
                "It only matters for assessment marks",
                "It prevents reassessment",
            ],
            0,
            "Correct. Good teamwork strengthens clinical reasoning.",
        )
    if "costs, benefits, limitations" in t:
        return pair(
            "What should be included when discussing care options with an owner?",
            [
                "Benefits, risks, limitations, costs, uncertainties, and home-care responsibilities",
                "Only the preferred option of the clinician",
                "Only the cost",
                "Only the diagnosis",
            ],
            0,
            "Correct. Shared decision-making requires balanced explanation.",
            "Why is 'not proceeding' sometimes included as an option?",
            [
                "Owners need honest discussion of all reasonable choices and their consequences",
                "Because treatment is never worthwhile",
                "Because diagnostics are illegal",
                "Because it avoids communication",
            ],
            0,
            "Correct. Ethical communication includes discussing limits to treatment.",
        )
    if "ambiguity or uncertainty" in t:
        return pair(
            "Why is tolerance of uncertainty important in clinical practice?",
            [
                "Because not every case has an immediate clear diagnosis",
                "Because guessing is acceptable",
                "Because reassessment is unnecessary",
                "Because uncertainty only occurs in research",
            ],
            0,
            "Correct. Clinical decisions often have to be made with incomplete information.",
            "What is the best response to diagnostic uncertainty?",
            [
                "Explain it clearly, manage the major risks, and adapt the plan as evidence develops",
                "Pretend the diagnosis is confirmed",
                "Delay all action until perfect certainty is achieved",
                "Ignore owner concerns",
            ],
            0,
            "Correct. Good clinicians communicate uncertainty and manage it actively.",
        )
    return None


def make_subject_pair(subject, correct1, distractors1, prompt1, prompt2, correct2, distractors2):
    return pair(
        prompt1,
        [correct1, *distractors1],
        0,
        f"Correct. {correct1}",
        prompt2,
        [correct2, *distractors2],
        0,
        f"Correct. {correct2}",
    )


def make_quiz(row):
    title = row["title"]
    ilo = row["ilo"]
    text = f"{title} {ilo}".lower()

    repeated = repeated_reasoning(ilo)
    if repeated:
        return repeated

    if "missing ilo" in text:
        return pair(
            f"In the session '{title}', what is the safest revision approach when the source wording is incomplete?",
            [
                "Return to the primary teaching material and anchor revision to the topic and learning context",
                "Invent an unrelated answer from another block",
                "Ignore the session entirely",
                "Memorise only the title without reviewing the topic",
            ],
            0,
            "Correct. When wording is incomplete, the source topic should guide revision.",
            f"What should still drive quiz focus for '{title}'?",
            [
                "The actual subject area of the session rather than a generic study-skills prompt",
                "A random anatomy fact",
                "Only the week number",
                "Only whether the session was a lecture or practical",
            ],
            0,
            "Correct. The session topic should still determine the quiz content.",
        )

    keyword_pairs = [
        (["guinea pig", "ophthalmic", "ophthal", "cornea", "uvea", "retina", "lens", "fundus", "ocular", "horner", "tear film", "pupil", "eye"], pair(
            "Which structure is part of the uveal tract?",
            ["The iris", "The sclera", "The optic chiasm", "The nictitating cartilage"],
            0,
            "Correct. The iris is part of the uveal tract.",
            "Why is accurate ophthalmic anatomy clinically important?",
            [
                "It underpins examination, lesion localisation, and treatment decisions",
                "It only matters in dissection exams",
                "It is unrelated to ophthalmic diagnosis",
                "It replaces physical examination",
            ],
            0,
            "Correct. Good ophthalmic reasoning depends on anatomy and examination technique.",
        )),
        (["vestibular", "nystagmus", "ataxia", "facial nerve", "cranial nerve", "wonky cat"], pair(
            "Which system is most strongly associated with nystagmus and head tilt?",
            ["The vestibular system", "The endocrine system", "The renal system", "The lymphatic system"],
            0,
            "Correct. Vestibular dysfunction commonly causes nystagmus and head tilt.",
            "Why are cranial nerve findings useful in neurological cases?",
            [
                "They help localise lesions to specific nerves or brain regions",
                "They only matter in ophthalmology",
                "They replace gait assessment",
                "They are irrelevant in ear disease",
            ],
            0,
            "Correct. Cranial nerve deficits are strongly localising.",
        )),
        (["spinal", "wobbly dog", "proprioception", "dermatome", "ascending sensory", "spinal cord", "peripheral nerve", "basal ganglia"], pair(
            "What is the main purpose of lesion localisation in a neurological case?",
            [
                "To identify the likely site of dysfunction before choosing differentials and tests",
                "To confirm the aetiology immediately",
                "To avoid the physical examination",
                "To replace diagnostic imaging",
            ],
            0,
            "Correct. Localisation is about where the lesion is, not yet what caused it.",
            "Which term refers to conscious or unconscious awareness of body position?",
            ["Proprioception", "Perfusion", "Opsonisation", "Accommodation"],
            0,
            "Correct. Proprioception concerns body position and movement sensing.",
        )),
        (["hypothyroidism", "hyperthyroidism", "hyperadrenocorticism", "hypoadrenocorticism", "diabetes mellitus", "hypercalcaemia", "hypocalcaemia", "ppid", "acromegaly", "diabetes insipidus", "endocrine"], pair(
            "Why are endocrine diseases often associated with multisystem clinical signs?",
            [
                "Because hormones affect many tissues and body systems",
                "Because endocrine organs only affect the skin",
                "Because they only cause local surgical lesions",
                "Because endocrine disorders never alter metabolism",
            ],
            0,
            "Correct. Hormonal disturbances often create widespread effects.",
            "What is a key principle when investigating endocrine disease?",
            [
                "Interpret the clinical picture together with appropriate laboratory and dynamic testing",
                "Rely on one sign only",
                "Ignore laboratory abnormalities",
                "Assume all endocrine patients have the same disease",
            ],
            0,
            "Correct. Endocrine diagnosis depends on combining signs with targeted testing.",
        )),
        (["kidney", "renal", "uraemia", "proteinuria", "aki", "ckd", "urinary"], pair(
            "What is a major difference between acute kidney injury and chronic kidney disease?",
            [
                "AKI is a more sudden process, whereas CKD reflects persistent or progressive chronic loss of renal function",
                "AKI only occurs in cats and CKD only in dogs",
                "CKD has no clinical pathology changes",
                "There is no practical difference between them",
            ],
            0,
            "Correct. Time course and chronicity are important distinctions.",
            "Why is proteinuria clinically important in renal medicine?",
            [
                "It can indicate glomerular disease and influences staging and management",
                "It only reflects lower airway disease",
                "It is never relevant if creatinine is normal",
                "It replaces blood pressure assessment",
            ],
            0,
            "Correct. Proteinuria is an important clue in renal disease work-up and management.",
        )),
        (["mastitis", "udder"], pair(
            "How is mastitis commonly classified in practice?",
            [
                "By clinical severity and by epidemiological pattern such as contagious versus environmental",
                "Only by coat colour",
                "Only by body condition score",
                "Only by milk yield",
            ],
            0,
            "Correct. Mastitis is commonly discussed in both clinical and epidemiological terms.",
            "Why is mastitis important beyond the affected udder quarter?",
            [
                "It has major effects on welfare, productivity, sustainability, and antimicrobial use",
                "It only changes teat colour",
                "It has no herd-level relevance",
                "It only matters at slaughter",
            ],
            0,
            "Correct. Mastitis has major welfare and herd-health implications.",
        )),
        (["dystocia", "parturition", "caesarean", "pregnancy", "abortion", "fertility", "bull", "broodmare", "oestrus", "ovariectomy", "orchiectomy", "cryptorchid", "neutering", "equine breeding", "bovine reproduction", "sheep reproduction"], pair(
            "Why is reproductive case management often species-specific?",
            [
                "Because normal breeding, gestation, parturition, and common diseases vary between species",
                "Because the reproductive tract is identical in all domestic animals",
                "Because reproduction only matters in farm animals",
                "Because surgery replaces all reproductive medicine",
            ],
            0,
            "Correct. Reproductive anatomy, physiology, and management vary markedly between species.",
            "What is a core principle when managing a reproductive case?",
            [
                "Link the history, reproductive stage, examination findings, and practical constraints",
                "Ignore timing within the reproductive cycle",
                "Assume every infertility case is infectious",
                "Treat before identifying the reproductive stage",
            ],
            0,
            "Correct. Reproductive reasoning depends on timing, physiology, and case context.",
        )),
        (["lymphoma", "leukaemia", "lymphoid", "oncology", "tumour", "neoplasia", "cancer"], pair(
            "What is a key first step in cancer case management?",
            [
                "Define the likely tumour type and extent of disease before final treatment planning",
                "Treat all masses identically without diagnosis",
                "Ignore staging if the animal is bright",
                "Assume all tumours are benign",
            ],
            0,
            "Correct. Diagnosis and staging are fundamental in oncology.",
            "Why does distinguishing benign from malignant disease matter?",
            [
                "Biological behaviour, prognosis, and treatment planning differ greatly",
                "It only changes the spelling of the diagnosis",
                "It is only relevant after surgery",
                "There is no difference in prognosis",
            ],
            0,
            "Correct. Behaviour and prognosis depend strongly on tumour type.",
        )),
        (["antibacterial", "beta-lactam", "protein synthesis", "metabolism and dna", "antimicrobial", "resistance", "anthelmintic", "ectoparasiticides", "antiprotozoals", "parasite", "cysticercosis"], pair(
            "What is a core principle of responsible antimicrobial or antiparasitic use?",
            [
                "Match the drug and protocol to the likely pathogen or parasite while minimising unnecessary use",
                "Use the broadest possible product in every case",
                "Ignore resistance concerns once treatment starts",
                "Treat without considering diagnosis or epidemiology",
            ],
            0,
            "Correct. Stewardship means justified, targeted, and sustainable drug use.",
            "Why does life cycle or mechanism of action matter in therapeutics?",
            [
                "It helps explain why a drug works, when it should be used, and how resistance can emerge",
                "It only matters in laboratory research",
                "It is unrelated to clinical dosing",
                "It replaces examination and diagnosis",
            ],
            0,
            "Correct. Understanding biology helps with drug choice and sustainable control.",
        )),
        (["residue", "abattoir", "meat", "milk hygiene", "fish", "eggs", "food safety", "public health", "dead stock", "condemned cow"], pair(
            "Why are food safety controls important in veterinary public health?",
            [
                "They reduce risks to consumers and support safe entry of animal products into the food chain",
                "They only improve shelf appearance",
                "They only matter after cooking",
                "They are unrelated to veterinary work",
            ],
            0,
            "Correct. Food safety controls protect public health.",
            "Why are traceability and surveillance important in food systems?",
            [
                "They help detect hazards, investigate problems, and prevent unsafe product reaching consumers",
                "They only affect pricing",
                "They replace hygiene measures",
                "They matter only for export paperwork",
            ],
            0,
            "Correct. Surveillance and traceability are central to food-chain safety.",
        )),
        (["notifiable", "scrapie", "bse", "tb", "swine fever", "reporting", "disease surveillance", "state veterinary"], pair(
            "What is the key principle when a notifiable disease is suspected?",
            [
                "Prompt official reporting and immediate attention to biosecurity and movement control",
                "Wait for routine review before acting",
                "Treat as a normal first-opinion case",
                "Ignore the legal implications until laboratory confirmation",
            ],
            0,
            "Correct. Notifiable disease suspicion changes the legal and practical response immediately.",
            "Why are surveillance systems important for animal health and public health?",
            [
                "They detect trends and outbreaks early enough to support control action",
                "They only exist for academic interest",
                "They remove the need for clinical vigilance",
                "They are only used in companion animals",
            ],
            0,
            "Correct. Surveillance supports early detection and control.",
        )),
        (["welfare", "behaviour", "wellbeing", "stress", "edi", "equality", "diversity", "inclusion", "feedback", "communication", "professionalism", "gdpr"], pair(
            "Why do professionalism topics matter in veterinary training and practice?",
            [
                "They affect safety, wellbeing, communication, ethics, and professional standards",
                "They are only relevant for coursework marks",
                "They do not affect clinical work",
                "They replace technical competence",
            ],
            0,
            "Correct. Professional skills have direct practical impact in veterinary work.",
            "What is a strong professional response when dealing with people or teams?",
            [
                "Use respectful, evidence-based, and reflective practice while protecting confidentiality and inclusion",
                "Ignore feedback and context",
                "Share confidential information if it is convenient",
                "Treat communication as separate from clinical care",
            ],
            0,
            "Correct. Good professionalism depends on respectful, reflective, and responsible practice.",
        )),
        (["clinical examination", "tpr", "auscultate", "pulse", "horse", "dog", "bovine clinical examination"], pair(
            "Why is a structured clinical examination important?",
            [
                "It improves safety and helps abnormal findings be interpreted in context",
                "It replaces history-taking",
                "It only matters in teaching practicals",
                "It avoids the need for normal reference ranges",
            ],
            0,
            "Correct. A structured exam improves both safety and interpretation.",
            "Why must normal reference ranges be understood before identifying disease?",
            [
                "Abnormality can only be recognised against an accurate normal baseline",
                "Reference ranges are irrelevant if the animal looks unwell",
                "They only matter in laboratory work",
                "Normal values never vary with species",
            ],
            0,
            "Correct. You need a normal baseline to interpret examination findings.",
        )),
        (["radiography", "ultrasound", "contrast", "imaging"], pair(
            "Why is imaging modality choice important?",
            [
                "Different modalities provide different information, strengths, and limitations",
                "Any imaging test is interchangeable",
                "Radiography always replaces ultrasound",
                "Ultrasound is only useful in orthopaedics",
            ],
            0,
            "Correct. Modality choice should match the clinical question.",
            "What is a key reason contrast studies may be used?",
            [
                "To outline structures that are otherwise difficult to evaluate on plain imaging",
                "To replace positioning",
                "To avoid the need for interpretation",
                "To make all lesions disappear",
            ],
            0,
            "Correct. Contrast can help define structure and function on imaging.",
        )),
        (["skin surgery", "suturing", "splenic surgery", "thyroidectomy", "surgery"], pair(
            "What is a key principle in planning surgery?",
            [
                "Choose an approach that fits the pathology, anatomy, risks, and aftercare requirements",
                "Use the same technique for every patient",
                "Ignore tissue handling and haemostasis",
                "Plan surgery without considering anatomy",
            ],
            0,
            "Correct. Surgical planning depends on pathology, anatomy, and practical risk.",
            "Why is aftercare important in surgical cases?",
            [
                "Complications, analgesia, monitoring, and recovery planning influence outcome",
                "Aftercare only matters for referral cases",
                "It is unrelated to prognosis",
                "Surgery ends once the skin is closed",
            ],
            0,
            "Correct. Good outcomes depend on postoperative planning as well as technique.",
        )),
        (["poison", "toxin"], pair(
            "What is a key first step in suspected poisoning?",
            [
                "Use a structured approach combining exposure history, timing, signs, and supportive care priorities",
                "Assume all acute illness is toxic",
                "Treat before taking any history",
                "Ignore the likely route of exposure",
            ],
            0,
            "Correct. Toxicology cases need structured reasoning based on exposure and signs.",
            "Why is preventing further exposure important?",
            [
                "It can limit worsening toxicity while the patient is stabilised and investigated",
                "It has no effect once signs begin",
                "It replaces supportive care",
                "It is only relevant in livestock",
            ],
            0,
            "Correct. Limiting ongoing exposure is a core principle of poisoning management.",
        )),
        (["dysuria", "urethral obstruction", "urolith", "lower urinary tract"], pair(
            "Which presentation should make you consider lower urinary tract disease urgently?",
            [
                "Dysuria or inability to pass urine, especially in a cat",
                "A stable skin mass",
                "An isolated cough after exercise",
                "A normal urinalysis in a well patient",
            ],
            0,
            "Correct. Dysuria and obstruction are key lower urinary tract concerns.",
            "Why is urethral obstruction a clinical emergency?",
            [
                "Because obstruction can rapidly cause life-threatening metabolic and urinary consequences",
                "Because it only causes mild discomfort",
                "Because it never affects prognosis",
                "Because it can always wait for routine review",
            ],
            0,
            "Correct. Urinary obstruction can become rapidly life-threatening.",
        )),
        (["tooth", "teeth", "dental", "triadan", "oral nerve block", "dental radiograph"], pair(
            "Why is dental radiography important in veterinary dentistry?",
            [
                "Important pathology may be hidden below the gingival margin and not visible on oral examination alone",
                "It is only used for cosmetic tooth assessment",
                "It replaces the need for oral examination",
                "It is irrelevant in cats and rabbits",
            ],
            0,
            "Correct. Dental radiography is essential because significant disease may be hidden below the crown.",
            "Why are oral nerve blocks useful during dental procedures?",
            [
                "They improve analgesia and can reduce the amount of general anaesthetic support needed",
                "They replace all aseptic technique",
                "They are only used in horses",
                "They make radiography unnecessary",
            ],
            0,
            "Correct. Oral nerve blocks are valuable analgesic techniques in dentistry.",
        )),
        (["cardiology", "myocardial hypertrophy", "congenital heart"], pair(
            "What is the difference between concentric and eccentric ventricular hypertrophy?",
            [
                "Concentric hypertrophy is associated with increased wall thickness, whereas eccentric hypertrophy is associated with chamber dilation and volume load",
                "There is no structural difference between them",
                "Concentric hypertrophy only occurs in atria",
                "Eccentric hypertrophy only occurs after death",
            ],
            0,
            "Correct. Pressure and volume overload produce different myocardial responses.",
            "Why is congenital heart disease clinically important?",
            [
                "It can cause major adaptive and maladaptive circulatory consequences from an early age",
                "It is always incidental and harmless",
                "It only affects the respiratory tract",
                "It can be diagnosed from body condition alone",
            ],
            0,
            "Correct. Congenital defects can have major functional consequences.",
        )),
        (["animal abuse"], pair(
            "Why is recognition of suspected animal abuse important in veterinary practice?",
            [
                "Veterinarians have a role in recognising welfare concerns and responding appropriately within the law",
                "It is only a police matter and never relevant to vets",
                "It only matters in referral practice",
                "It replaces clinical examination",
            ],
            0,
            "Correct. Recognition and appropriate action are part of veterinary welfare responsibilities.",
            "Why does legislation matter in suspected abuse cases?",
            [
                "Legal frameworks shape reporting, documentation, and welfare intervention",
                "Legislation is irrelevant once injury is recognised",
                "It only affects insurance claims",
                "It only matters for livestock",
            ],
            0,
            "Correct. Welfare legislation is central to appropriate action in abuse cases.",
        )),
        (["dyspnoea", "cough", "sneezing", "nasal discharge", "respiratory", "pneumonia", "oxygen supplementation"], pair(
            "Why is respiratory distress treated as an urgent clinical problem?",
            [
                "Impaired gas exchange can rapidly compromise oxygen delivery and patient stability",
                "Respiratory disease is always self-limiting",
                "It only matters after radiography",
                "Upper airway signs never affect triage priority",
            ],
            0,
            "Correct. Respiratory compromise can become rapidly life-threatening.",
            "What is a key principle when approaching a respiratory case?",
            [
                "Match the history, pattern of signs, and stabilisation needs before selecting diagnostics and treatment",
                "Use the same treatment plan for every coughing or dyspnoeic patient",
                "Avoid oxygen therapy until every test is complete",
                "Ignore localisation within the respiratory tract",
            ],
            0,
            "Correct. Respiratory cases need localisation, stabilisation, and a structured diagnostic plan.",
        )),
        (["arrhythmia", "ecg", "murmur", "cardiac", "cardiology", "myxomatous mitral valve", "dilated cardiomyopathy", "aortic stenosis", "pulmonic stenosis", "patent ductus arteriosus"], pair(
            "Why are ECG and cardiac diagnostics important in small animal cardiology?",
            [
                "They help characterise rhythm and structural disease so treatment can be targeted appropriately",
                "They replace physical examination and history",
                "They are only useful in congenital disease",
                "They are irrelevant if a murmur is present",
            ],
            0,
            "Correct. Cardiac diagnostics are used to define rhythm problems and structural disease.",
            "Why does classifying a murmur or arrhythmia matter?",
            [
                "It helps narrow the likely disease process and guides further tests and treatment",
                "It only changes how the notes are written",
                "It is only relevant in referral hospitals",
                "It has no prognostic value",
            ],
            0,
            "Correct. Accurate cardiac characterisation guides diagnosis and management.",
        )),
        (["veterinary surgeons act", "supporting guidance", "unqualified persons", "code of professional conduct"], pair(
            "Why does the Veterinary Surgeons Act matter to students and veterinary teams?",
            [
                "It defines legal limits on who may perform veterinary surgery and under what conditions",
                "It only applies to food animal medicine",
                "It is unrelated to clinical placements",
                "It replaces professional guidance",
            ],
            0,
            "Correct. The Act sets the legal framework for who may do what in practice.",
            "Why is RCVS supporting guidance important alongside legislation?",
            [
                "It helps interpret how legal and professional duties apply in real clinical situations",
                "It only matters after court proceedings",
                "It replaces the Veterinary Surgeons Act",
                "It is optional and unrelated to conduct",
            ],
            0,
            "Correct. Professional guidance helps apply law and conduct standards in practice.",
        )),
        (["lymphatic", "lymph node", "lymphatic vessels"], pair(
            "What is the main function of the lymphatic system?",
            [
                "To return interstitial fluid and support immune surveillance and filtration",
                "To oxygenate blood directly",
                "To replace the venous system completely",
                "To produce synovial fluid",
            ],
            0,
            "Correct. The lymphatic system returns tissue fluid and supports immune function.",
            "Why are lymph nodes clinically important?",
            [
                "They filter lymph and can reflect inflammatory, infectious, or neoplastic disease",
                "They only matter in embryology",
                "They are unrelated to oncology",
                "They replace the spleen in all functions",
            ],
            0,
            "Correct. Lymph nodes are important in both immune function and disease assessment.",
        )),
    ]

    for keys, quiz in keyword_pairs:
        if any(k in text for k in keys):
            return quiz

    action_match = re.match(r"^(define|describe|explain|outline|identify|list|state|summarise|recognise|discuss|compare|apply)\s+(.+?)(?:\.|;|$)", ilo, flags=re.I)
    if action_match:
        concept = clean(action_match.group(2)).rstrip(".")
        short = concept[:120]
        return pair(
            f"Which answer best fits the learning focus '{short}'?",
            [
                f"A clinically relevant explanation of {short}",
                "An unrelated fact from another body system",
                "Only the week number and content type",
                "A response that avoids the topic entirely",
            ],
            0,
            f"Correct. The ILO is asking for clinically relevant understanding of {short}.",
            f"Why is understanding '{short}' important in this session?",
            [
                "Because the topic informs diagnosis, management, interpretation, or professional decision-making",
                "Because it has no clinical relevance",
                "Because it only matters for memorising titles",
                "Because it replaces reasoning from the rest of the case",
            ],
            0,
            f"Correct. {short} has clear clinical or professional relevance in context.",
        )

    title_map = {
        "management of the breeding mare and foal case seminar": pair(
            "When planning breeding management for a mare, what should be considered alongside reproductive goals?",
            [
                "Clinical findings, finances, timing, and practical management constraints",
                "Only the mare's coat colour",
                "Only the stallion's breed popularity",
                "Only the cost of feed",
            ],
            0,
            "Correct. Breeding plans must balance reproductive goals with practical and financial realities.",
            "Why is early recognition of common foal problems important?",
            [
                "Neonatal foals can deteriorate rapidly and may need prompt supportive or emergency care",
                "Foal disease is always slow and self-limiting",
                "It only matters after weaning",
                "It is unrelated to prognosis",
            ],
            0,
            "Correct. Foals can become critically ill quickly, so early recognition matters.",
        ),
        "urinary diseases of farm animals": pair(
            "Why is a structured approach important in urinary disease of farm animals?",
            [
                "Because urinary signs have multiple differentials and sample collection can be challenging in practice",
                "Because urinary disease can be diagnosed from species alone",
                "Because farm animals never need urine sampling",
                "Because pigmenturia and haematuria are identical",
            ],
            0,
            "Correct. Farm animal urinary cases need structured reasoning and practical sampling decisions.",
            "Why must haemoglobinuria, haematuria, and myoglobinuria be distinguished?",
            [
                "They point toward different pathophysiological processes and differentials",
                "They are interchangeable terms",
                "Only haematuria is clinically relevant",
                "They only differ by urine colour intensity",
            ],
            0,
            "Correct. These findings have different meanings and differentials.",
        ),
        "small animal approach to lower urinary tract disease case seminar": pair(
            "Why is history-taking especially important in lower urinary tract disease?",
            [
                "Signalment, species, chronicity, and obstruction signs help prioritise the differential list",
                "History has little value once dysuria is seen",
                "Only urinalysis matters",
                "History is only relevant in dogs, not cats",
            ],
            0,
            "Correct. Signalment and case history are central in LUTD reasoning.",
            "Which framework is often used to structure differentials in complex cases?",
            ["DAMNIT V", "ASA", "HACCP", "RIDDOR"],
            0,
            "Correct. DAMNIT V is a common differential-building framework.",
        ),
        "endocrine disorders of the horse": pair(
            "Which equine endocrine disorder is classically associated with laminitis risk in older horses?",
            [
                "Pituitary pars intermedia dysfunction",
                "Primary hyperparathyroidism only",
                "Hypoadrenocorticism",
                "Nephrogenic diabetes insipidus",
            ],
            0,
            "Correct. PPID is a key equine endocrine disease associated with laminitis risk.",
            "Why is understanding aetiopathogenesis useful in endocrine cases?",
            [
                "It helps explain diagnosis, prognosis, and management choices",
                "It only matters in pathology exams",
                "It is unrelated to treatment decisions",
                "It replaces clinical examination",
            ],
            0,
            "Correct. Mechanism helps guide both diagnosis and management.",
        ),
        "urinary diseases of equids": pair(
            "Why can urinary disease in equids be diagnostically challenging?",
            [
                "Multiple problems such as renal disease, infection, obstruction, pigmenturia, and PUPD may present with overlapping signs",
                "Equids only develop one type of urinary disease",
                "Urinary disease is diagnosed from appetite alone",
                "Equids do not develop obstructive urinary disease",
            ],
            0,
            "Correct. Equine urinary disease includes several overlapping syndromes.",
            "What is a key reason prognosis matters in equine urinary cases?",
            [
                "Management decisions often depend on the severity, practicality, and likely outcome of disease",
                "Prognosis is irrelevant in equids",
                "It only matters after slaughter",
                "It only matters if surgery is impossible",
            ],
            0,
            "Correct. Practical case management depends heavily on likely outcome.",
        ),
    }
    title_key = title.lower()
    if title_key in title_map:
        return title_map[title_key]

    return pair(
        f"In the session '{title}', which revision approach best fits the ILO '{ilo[:120]}'?",
        [
            "Focus on the stated topic and be able to apply it clinically or professionally",
            "Revise an unrelated topic from another block",
            "Memorise the week number only",
            "Ignore the content because the wording is long",
        ],
        0,
        "Correct. The quiz should remain tied to the actual session topic.",
        "Why should this ILO be revised in context rather than as an isolated phrase?",
        [
            "Because meaning comes from the lecture or case topic and its clinical use",
            "Because context never affects interpretation",
            "Because titles are irrelevant",
            "Because all ILOs are interchangeable",
        ],
        0,
        "Correct. Context is important for accurate interpretation and application.",
    )


def main():
    rows = parse_missing()
    entries = []
    for row in rows:
        entries.append({**row, "quiz": make_quiz(row)})
    OUTPUT_PATH.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(entries)} entries to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
