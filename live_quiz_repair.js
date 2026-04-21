const fs = require("fs");
const path = require("path");

const root = "C:/Users/jamie/Documents/New project";
const dataPath = path.join(root, "ilos-data.json");
const jsPath = path.join(root, "ilos-data.js");

function quiz(prompt, options, correctIndex, correctFeedback) {
  return { prompt, options, correctIndex, correctFeedback };
}

function makeReplacement(item) {
  const ilo = (item.ilo || "").trim();
  const lower = ilo.toLowerCase();

  if (lower === "explain why strict aseptic technique is important when performing surgery and outline how this would be achieved") {
    return [
      quiz("What is the main consequence of poor aseptic technique during surgery?", ["Increased contamination and higher surgical site infection risk", "Improved tissue healing speed", "Loss of the need for wound care", "Guaranteed shorter anaesthetic time"], 0, "Correct. Poor aseptic technique increases contamination and infection risk."),
      quiz("Which measure helps achieve aseptic technique during surgery?", ["Appropriate patient preparation and sterile instrument handling", "Touching sterile instruments after handling non-sterile surfaces", "Skipping clipping and skin preparation", "Using antibiotics instead of sterile technique"], 0, "Correct. Asepsis depends on correct preparation and sterile handling.")
    ];
  }
  if (lower === "explain why the antibiotics amoxicillin and clavulanic acid are often given together in combination") {
    return [
      quiz("What is the role of clavulanic acid in the amoxicillin-clavulanate combination?", ["It inhibits some beta-lactamases and protects amoxicillin activity", "It converts amoxicillin into a sedative", "It blocks folate synthesis directly", "It acts only as a flavouring excipient"], 0, "Correct. Clavulanic acid helps protect amoxicillin from some beta-lactamases."),
      quiz("Why is this combination useful clinically?", ["It can extend useful activity against beta-lactamase-producing bacteria", "It removes the need for bacterial diagnosis", "It makes all infections bacteriostatic", "It avoids the need for dosing intervals"], 0, "Correct. The combination may improve activity where beta-lactamase is relevant.")
    ];
  }
  if (lower.includes("foot trimming crush")) {
    return [
      quiz("What is the purpose of a foot trimming crush in bovine claw work?", ["Safe restraint of the cow during examination and treatment", "Measurement of milk yield", "Replacement of analgesia in painful cases", "Pregnancy diagnosis during trimming"], 0, "Correct. A trimming crush provides safer restraint for bovine foot work."),
      quiz("Why might analgesia be an additional aid to restraint during painful claw procedures?", ["It reduces pain-driven reactions and improves safety and welfare", "It replaces the need for any physical restraint", "It is used only after the procedure ends", "It prevents hoof horn growth"], 0, "Correct. Analgesia improves welfare and can reduce dangerous reactions.")
    ];
  }
  if (lower === "discuss the risks associated with anaesthesia in exotic species and suggest reasons for the higher risk compared to dogs and cats.") {
    return [
      quiz("Which factor contributes to the higher anaesthetic risk often seen in exotic species?", ["Species-specific physiological and airway challenges", "Guaranteed ease of monitoring in all exotic patients", "Uniform drug responses across all taxa", "Absence of thermal instability"], 0, "Correct. Exotic patients often present species-specific physiological and airway challenges."),
      quiz("Which peri-anaesthetic issue is especially important in many exotic patients?", ["Thermal support and close physiological monitoring", "Avoiding all airway planning", "Using the dog protocol unchanged", "Skipping recovery planning"], 0, "Correct. Thermal instability and monitoring are especially important in many exotic patients.")
    ];
  }
  if (lower === "explain why poultry transport is a welfare concern") {
    return [
      quiz("Which transport factor is especially important for poultry welfare?", ["Temperature and ventilation during transport", "The paint colour of the vehicle", "Whether the route uses a motorway", "The breed name written on the paperwork"], 0, "Correct. Thermal environment and ventilation are major welfare determinants."),
      quiz("Which welfare problem can develop during poultry transport?", ["Thermal stress and handling-related injury", "Immediate ruminal acidosis", "Cruciate ligament rupture", "Dentigerous cyst formation"], 0, "Correct. Poultry transport can expose birds to thermal and handling stress.")
    ];
  }
  if (lower === "explain the requirements for medicine record keeping and the reporting of adverse reactions") {
    return [
      quiz("What is a key reason medicine records are required in production animal practice?", ["Traceability and legal compliance", "They replace withdrawal periods", "They are optional if treatment works", "They are needed only for controlled drugs"], 0, "Correct. Medicine records support traceability and legal compliance."),
      quiz("Why should adverse reactions be reported?", ["To support pharmacovigilance and medicine safety monitoring", "To replace the clinical record", "Only if the drug was ineffective", "Only for human medicines"], 0, "Correct. Reporting adverse reactions supports pharmacovigilance.")
    ];
  }
  if (lower.includes("under care")) {
    return [
      quiz("What does the RCVS 'Under Care' concept support in practice?", ["A vet’s professional basis for taking responsibility and prescribing", "Automatic prescribing without knowledge of the patient", "Removal of the need for clinical assessment", "A rule that applies only to imaging referrals"], 0, "Correct. 'Under Care' underpins professional responsibility and prescribing."),
      quiz("Which statement best fits a patient being appropriately 'Under Care'?", ["The vet has sufficient knowledge of the animal or group to take responsibility", "Any previous contact with the practice is always enough", "Owner preference alone determines it", "It is unrelated to prescribing decisions"], 0, "Correct. Being 'Under Care' means the vet has sufficient relevant knowledge to take responsibility.")
    ];
  }
  if (lower === "identify reputable sources of information on veterinary poisonings") {
    return [
      quiz("Which source is most appropriate for checking toxic dose information in a poisoning case?", ["A reputable veterinary toxicology reference source", "An unverified anecdotal forum", "A general pet blog with no references", "The first social media reply available"], 0, "Correct. Toxicology decisions should use reputable veterinary sources."),
      quiz("What is the main benefit of using a reputable toxicology source?", ["Accurate species-relevant risk assessment and management guidance", "It removes the need to know the toxin involved", "It proves every poisoning diagnosis immediately", "It replaces clinical examination"], 0, "Correct. Good sources support accurate, species-appropriate management.")
    ];
  }
  if (lower === "apply reputable sources of information to diagnose and create a management plan for a range of common poisonings in different species") {
    return [
      quiz("What is the first step in planning management for a suspected poisoning case?", ["Identify the toxin, likely dose, timing, and current clinical status", "Give every antidote available immediately", "Assume all poisonings are managed the same way", "Delay assessment until laboratory confirmation returns"], 0, "Correct. Management depends on toxin, exposure details, and patient status."),
      quiz("Why do poisoning plans differ between species and toxins?", ["Because toxic dose, metabolism, and treatment priorities vary", "Because all toxins behave identically across species", "Because decontamination is never relevant", "Because supportive care has no role in toxicology"], 0, "Correct. Toxicology management is species- and toxin-specific.")
    ];
  }
  if (lower.includes("physical condition, welfare and nutritional status")) {
    return [
      quiz("What is the value of standardised scoring techniques in herd health work?", ["They allow consistent benchmarking and comparison over time or between groups", "They replace direct observation of animals", "They are useful only for companion animals", "They make legislation irrelevant"], 0, "Correct. Standardised scoring supports consistent herd-level comparison."),
      quiz("Why should body condition and welfare be assessed systematically in a herd?", ["To identify management problems and advise on husbandry and feeding", "To diagnose every disease without further investigation", "To replace all individual examinations", "To avoid using population data"], 0, "Correct. Systematic scoring helps identify herd-level management and welfare issues.")
    ];
  }
  if (lower === "summarise relevant sources of information on feline infectious agents to help with diagnosis, treatment and management") {
    return [
      quiz("What should a good reference source help you decide in a feline infectious disease case?", ["Likely differentials, diagnostics, treatment, and control measures", "Only the breed of the patient", "Whether the patient should receive orthopaedic surgery", "Only the bodyweight conversion to pounds"], 0, "Correct. Good sources support diagnosis, treatment, and control planning."),
      quiz("Why is a reliable information source important in feline infectious disease management?", ["Diagnosis and treatment depend on accurate agent-specific information", "Any general cat-care source is enough for infectious disease work-up", "All feline infectious diseases are managed identically", "Reference sources are only useful after treatment fails"], 0, "Correct. Accurate, agent-specific information matters for management.")
    ];
  }
  if (lower === "list, explain and apply the parameters used to classify lymphoma.") {
    return [
      quiz("Which parameter is commonly used to classify lymphoma?", ["Anatomic distribution and cell phenotype", "Coat colour and body condition", "Heart rate alone", "Urine specific gravity only"], 0, "Correct. Lymphoma classification commonly uses site and cell phenotype among other parameters."),
      quiz("Why does lymphoma classification matter clinically?", ["It informs prognosis and may influence treatment planning", "It has no effect on diagnosis or management", "It is relevant only in post-mortem work", "It replaces the need for cytology or histopathology"], 0, "Correct. Classification helps with prognosis and management.")
    ];
  }
  if (lower.includes("mastitis") && lower.includes("environmental sustainability")) {
    return [
      quiz("Why is mastitis important beyond individual cow health?", ["It affects productivity, welfare, and environmental sustainability", "It has no effect on milk production", "It is relevant only at slaughter", "It affects only teat appearance and nothing else"], 0, "Correct. Mastitis has major welfare and production consequences."),
      quiz("Which is a recognised way to classify mastitis?", ["By clinical presentation and epidemiological pattern", "Only by the colour of milk", "Only by breed of the cow", "Only by body condition score"], 0, "Correct. Mastitis can be classified clinically and epidemiologically.")
    ];
  }
  if (lower.includes("hypothermia in lambs")) {
    return [
      quiz("Which early management step is important for a hypothermic lamb?", ["Prompt warming and attention to energy or colostrum support", "Delaying intervention until the ewe refuses the lamb", "Immediate exercise to generate heat", "Withholding feeding until fully mobile"], 0, "Correct. Early warming and support are central in hypothermic lambs."),
      quiz("Why is hypothermia a major neonatal problem in lambs?", ["It can rapidly become life-threatening and is linked to poor neonatal survival", "It matters only after weaning", "It is always harmless if the lamb is breathing", "It affects only lamb growth months later"], 0, "Correct. Hypothermia is a major immediate threat to neonatal lamb survival.")
    ];
  }
  if (lower.includes("differential diagnosis and management of endocrine and splenic pathology")) {
    return [
      quiz("Why is a differential diagnosis list important in endocrine and splenic pathology?", ["Different endocrine and splenic disorders can present similarly but require different management", "All splenic and endocrine disorders are treated the same way", "Differentials are unnecessary once a mass is found", "Only histology matters, not clinical reasoning"], 0, "Correct. Differential diagnosis matters because these conditions can overlap in presentation."),
      quiz("Which investigation is often relevant when working up splenic pathology?", ["Diagnostic imaging such as ultrasound", "Otoscopy", "Patellar reflex testing", "Nerve block localisation"], 0, "Correct. Imaging is commonly important in splenic work-up.")
    ];
  }
  if (lower.includes("urinary tract disorders") && lower.includes("equids")) {
    return [
      quiz("Which presentation is included within the equine urinary tract disorders covered by this ILO?", ["Pigmenturia", "Patent ductus arteriosus", "Sarcoid", "Mastitis"], 0, "Correct. Pigmenturia is one of the urinary presentations listed."),
      quiz("Why must prognosis and management differ between obstructive disease and uncomplicated infection in equine urinary cases?", ["The underlying pathology and urgency are different", "All urinary disorders in equids behave identically", "Obstructive disease is never urgent", "Infection and obstruction require the same treatment plan in every case"], 0, "Correct. Different urinary disorders have different urgency and management needs.")
    ];
  }
  if (lower.includes("welfare legislation") && lower.includes("suspected animal abuse")) {
    return [
      quiz("What does welfare legislation provide in suspected animal abuse cases?", ["The legal framework for action, protection, and documentation", "A reason to avoid recording findings", "A rule that abuse concerns are only police matters", "A substitute for clinical examination"], 0, "Correct. Welfare legislation underpins action and responsibility in suspected abuse cases."),
      quiz("Which step is important when abuse is suspected?", ["Document findings carefully and act within legal and professional guidance", "Alter the record to fit the owner’s explanation", "Delay recording until a prosecution begins", "Ignore welfare concerns until conviction is proven"], 0, "Correct. Careful documentation and lawful action are essential.")
    ];
  }
  if (lower.includes("indcations for diagnostic tests in the cardiac patient") || lower.includes("indications for diagnostic tests in the cardiac patient")) {
    return [
      quiz("What is the purpose of diagnostic tests in a cardiac patient?", ["To define the lesion, assess severity, and guide management", "To replace auscultation and examination completely", "To avoid creating a differential list", "To confirm every murmur has the same cause"], 0, "Correct. Cardiac diagnostics are used to define disease and guide management."),
      quiz("Which test is especially useful for structural assessment of the heart?", ["Echocardiography", "Urine dipstick", "Otoscopy", "Orthopaedic radiography"], 0, "Correct. Echocardiography is central to structural cardiac assessment.")
    ];
  }
  if (lower.includes("appropriate management of patients presenting with common respiratory emergencies")) {
    return [
      quiz("What is the first priority when managing a patient with a respiratory emergency?", ["Stabilise the patient and minimise respiratory stress", "Perform exhaustive diagnostics before oxygen support", "Delay intervention until imaging is complete", "Assume every case is cardiac until proven otherwise"], 0, "Correct. Respiratory emergencies require prompt stabilisation."),
      quiz("Why does management need to be adapted to the specific respiratory emergency?", ["Different causes of respiratory distress need different immediate interventions", "All respiratory emergencies are treated identically", "Emergency management matters only after diagnosis is complete", "Respiratory emergencies never require oxygen support"], 0, "Correct. Immediate priorities differ between causes of respiratory distress.")
    ];
  }
  if (lower.includes("data derived from a detailed bovine respiratory disease (brd) investigation")) {
    return [
      quiz("What is the value of interpreting data from a BRD investigation?", ["It helps identify likely drivers of disease and appropriate control measures", "It replaces examination of affected calves", "It proves all respiratory disease is infectious", "It is useful only after the outbreak has ended"], 0, "Correct. Interpreting investigation data guides control strategy."),
      quiz("Which information is especially useful in a BRD investigation?", ["Clinical patterns together with management, environment, and treatment records", "Only the farm postcode", "Only one rectal temperature from one calf", "Only whether the calves are male or female"], 0, "Correct. BRD investigation depends on integrating case and management data.")
    ];
  }

  if (lower.includes("asa classification")) {
    return [
      quiz(
        "A patient with mild systemic disease should usually be assigned which ASA class?",
        ["ASA II", "ASA I", "ASA IV", "ASA V"],
        0,
        "Correct. ASA II is used for a patient with mild systemic disease."
      ),
      quiz(
        "What is the main purpose of assigning an ASA class before anaesthesia?",
        [
          "To communicate pre-anaesthetic risk in a standardised way",
          "To choose the endotracheal tube size directly",
          "To replace the physical examination",
          "To determine the exact anaesthetic protocol automatically",
        ],
        0,
        "Correct. The ASA class standardises communication of patient risk."
      ),
    ];
  }

  if (lower.includes("cartilage within a synovial joint")) {
    return [
      quiz(
        "Which feature is typical of articular cartilage in a synovial joint?",
        [
          "It is avascular and composed mainly of chondrocytes embedded in extracellular matrix",
          "It contains a rich direct blood supply from periosteal vessels",
          "It is lined by respiratory epithelium",
          "It is primarily made of dense regular collagen bundles with no matrix",
        ],
        0,
        "Correct. Articular cartilage is avascular and consists of chondrocytes within an extracellular matrix."
      ),
      quiz(
        "What is a key function of articular cartilage within a synovial joint?",
        [
          "To provide a smooth low-friction load-bearing surface",
          "To anchor tendons directly to bone",
          "To generate synovial fluid",
          "To prevent all joint movement",
        ],
        0,
        "Correct. Articular cartilage helps joints move smoothly while distributing load."
      ),
    ];
  }

  if (lower.includes("growth in bones and cartilage")) {
    return [
      quiz(
        "Longitudinal growth of many bones occurs primarily at the:",
        [
          "Growth plate by endochondral ossification",
          "Articular cartilage only",
          "Periosteum by intramembranous ossification alone",
          "Joint capsule",
        ],
        0,
        "Correct. Longitudinal bone growth occurs at the physis via endochondral ossification."
      ),
      quiz(
        "Which process best describes normal growth of a cartilage model into bone during development?",
        [
          "Endochondral ossification",
          "Caseous necrosis",
          "Fibrous metaplasia",
          "Haemolysis",
        ],
        0,
        "Correct. Endochondral ossification is the key developmental process."
      ),
    ];
  }

  if (lower.includes("osteochondritis dissecans")) {
    return [
      quiz(
        "Osteochondritis dissecans is most closely linked to failure of which developmental process?",
        [
          "Endochondral ossification",
          "Primary haemostasis",
          "Intramembranous ossification of flat bones only",
          "Fibrocartilage mineralisation in tendons",
        ],
        0,
        "Correct. OCD is associated with disturbed endochondral ossification."
      ),
      quiz(
        "A classic consequence of osteochondritis dissecans within a joint is:",
        [
          "Formation of a cartilage flap and joint inflammation",
          "Immediate fracture healing",
          "Generalised skeletal muscle hypertrophy",
          "Loss of all synovial fluid production",
        ],
        0,
        "Correct. OCD can produce a cartilage flap and secondary synovitis."
      ),
    ];
  }

  if (lower.includes("computed tomography")) {
    return [
      quiz(
        "What is a major advantage of CT over standard radiography?",
        [
          "It provides cross-sectional imaging with reduced superimposition",
          "It uses no ionising radiation",
          "It always gives a functional cardiovascular assessment",
          "It can image only soft tissue and not bone",
        ],
        0,
        "Correct. CT reduces superimposition and provides cross-sectional detail."
      ),
      quiz(
        "Which safety issue is especially relevant during CT imaging?",
        [
          "Exposure to ionising radiation and the need for appropriate safety controls",
          "Risk of local anaesthetic toxicity from every scan",
          "The requirement for sterile gowning for image acquisition in all cases",
          "Universal need for open thoracotomy before positioning",
        ],
        0,
        "Correct. CT uses ionising radiation, so safety controls matter."
      ),
    ];
  }

  if (lower === "define asepsis" || lower.includes("achieving asepsis")) {
    return [
      quiz(
        "What is asepsis?",
        [
          "Prevention or minimisation of contamination by microorganisms",
          "Complete absence of oxygen in tissues",
          "The use of analgesics before surgery",
          "A method of wound closure without sutures",
        ],
        0,
        "Correct. Asepsis means preventing contamination by microorganisms."
      ),
      quiz(
        "Which measure directly contributes to achieving asepsis in surgery?",
        [
          "Appropriate patient preparation and sterile handling of instruments",
          "Using the same gloves for clipping and wound closure",
          "Skipping skin preparation if prophylactic antibiotics are given",
          "Touching sterile instruments after contacting non-sterile surfaces",
        ],
        0,
        "Correct. Achieving asepsis depends on coordinated sterile preparation and handling."
      ),
    ];
  }

  if (lower.includes("prophylactic antimicrobials") && lower.includes("ssi")) {
    return [
      quiz(
        "What is the role of prophylactic antimicrobials in relation to surgical site infections?",
        [
          "To reduce infection risk when used appropriately in the right cases and at the right time",
          "To replace aseptic technique during surgery",
          "To sterilise contaminated tissue after closure",
          "To remove the need for surgical skin preparation",
        ],
        0,
        "Correct. Prophylactic antimicrobials can reduce SSI risk when used appropriately, but they do not replace asepsis."
      ),
      quiz(
        "Which principle best fits appropriate prophylactic antimicrobial use in surgery?",
        [
          "Use them selectively according to procedure risk and timing principles",
          "Give them for every surgery regardless of contamination risk",
          "Delay them until infection is already established",
          "Use them instead of good surgical technique",
        ],
        0,
        "Correct. Prophylactic antimicrobials should be used selectively and appropriately."
      ),
    ];
  }

  if (lower.includes("aseptic technique") || lower.includes("asepsis") || lower.includes("surgical site infections") || lower.includes("ssis")) {
    return [
      quiz(
        "Why is aseptic technique important during surgery?",
        [
          "It reduces contamination and lowers the risk of surgical site infection",
          "It eliminates the need for tissue handling principles",
          "It guarantees wounds heal without monitoring",
          "It is relevant only once the wound is already infected",
        ],
        0,
        "Correct. Aseptic technique aims to minimise contamination and SSI risk."
      ),
      quiz(
        "Which measure is part of achieving asepsis in surgery?",
        [
          "Appropriate patient preparation, surgeon preparation, and sterile instrument handling",
          "Skipping skin preparation if prophylactic antibiotics are used",
          "Handling sterile instruments with bare hands once surgery starts",
          "Using the same gloves for clipping and wound closure",
        ],
        0,
        "Correct. Asepsis relies on coordinated sterile preparation and handling."
      ),
    ];
  }

  if (lower.includes("surgical wound") && lower.includes("skin sutures")) {
    return [
      quiz(
        "Why do different tissues in a surgical wound heal at different rates?",
        [
          "They differ in vascularity, cell turnover, and tissue function",
          "All tissues heal at the same rate if the skin is closed",
          "Healing speed depends only on the suture colour",
          "Deep tissues always heal more slowly than skin in every case",
        ],
        0,
        "Correct. Healing time varies with tissue biology and blood supply."
      ),
      quiz(
        "When should skin sutures be removed?",
        [
          "When expected skin healing is adequate for that species and site",
          "At a fixed interval for all patients regardless of tissue or species",
          "Only after the deepest tissue layer has fully remodelled",
          "As soon as granulation tissue appears",
        ],
        0,
        "Correct. Skin suture removal depends on expected skin healing in that patient and site."
      ),
    ];
  }

  if (lower.includes("cat skin to dog skin") && lower.includes("removal of sutures")) {
    return [
      quiz(
        "Compared with dogs, cat skin generally tends to:",
        [
          "Heal more slowly and be more delicate, so suture removal timing may differ",
          "Heal instantly once apposed",
          "Require no skin sutures in most cases",
          "Have greater tensile strength than dog skin at all times",
        ],
        0,
        "Correct. Cat skin is often more delicate and may influence wound management decisions."
      ),
      quiz(
        "What is the practical implication of slower skin healing in cats?",
        [
          "Suture removal timing may need to be more cautious than in dogs",
          "Cats should never have skin sutures placed",
          "Bandaging replaces the need for closure",
          "Healing differences have no clinical consequence",
        ],
        0,
        "Correct. Slower or more delicate healing can affect aftercare and suture removal timing."
      ),
    ];
  }

  if (lower.includes("anatomy of the stifle joint")) {
    return [
      quiz(
        "Which structures are found within the stifle joint?",
        [
          "Menisci and cruciate ligaments",
          "Acetabular labrum and round ligament of the femur",
          "Annulus fibrosus and nucleus pulposus",
          "Suspensory ligament and check ligament",
        ],
        0,
        "Correct. Menisci and cruciate ligaments are key internal structures of the stifle."
      ),
      quiz(
        "The stifle is functionally most comparable to which type of joint?",
        [
          "A modified hinge joint",
          "A ball-and-socket joint",
          "A pivot joint",
          "A plane joint",
        ],
        0,
        "Correct. The stifle functions mainly as a modified hinge joint."
      ),
    ];
  }

  if (lower.includes("cruciate ligaments") && lower.includes("menisci")) {
    return [
      quiz(
        "What is a key role of the cruciate ligaments in the stifle?",
        [
          "To limit abnormal cranial-caudal movement and rotational instability",
          "To deepen the acetabulum",
          "To attach the patella to the tibia only",
          "To generate synovial fluid",
        ],
        0,
        "Correct. Cruciate ligaments are essential stabilisers of the stifle."
      ),
      quiz(
        "What is an important function of the menisci within the stifle?",
        [
          "Load distribution and improved congruity between femur and tibia",
          "Production of red blood cells",
          "Innervation of distal limb muscles",
          "Formation of collateral ligaments",
        ],
        0,
        "Correct. Menisci improve congruity and help distribute load."
      ),
    ];
  }

  if (lower.includes("tendons and ligaments have limited ability for repair")) {
    return [
      quiz(
        "Why do tendons and ligaments often heal poorly after injury?",
        [
          "They have relatively poor blood supply and low cellularity compared with many other tissues",
          "They are lined by transitional epithelium",
          "They are unable to form any collagen during repair",
          "They heal only if enclosed within bone",
        ],
        0,
        "Correct. Limited vascularity and cellularity contribute to slow, imperfect repair."
      ),
      quiz(
        "Why is healed tendon or ligament tissue often mechanically inferior to normal tissue?",
        [
          "Repair tissue is less well organised and has poorer collagen alignment",
          "The repaired tissue becomes cartilage",
          "Elastic fibres completely replace collagen",
          "Healing always restores original architecture exactly",
        ],
        0,
        "Correct. Repair tissue usually has inferior organisation and biomechanics."
      ),
    ];
  }

  if (lower.includes("prepare the skin overlying a surgical site")) {
    return [
      quiz(
        "What is the purpose of surgical skin preparation before incision?",
        [
          "To reduce surface contamination before entering deeper tissues",
          "To sterilise all deeper tissues permanently",
          "To eliminate the need for aseptic instrument handling",
          "To increase skin oil content and barrier thickness",
        ],
        0,
        "Correct. Skin preparation reduces surface contamination before surgery."
      ),
      quiz(
        "Which step is part of appropriate skin preparation for surgery?",
        [
          "Clipping and antiseptic preparation performed in a controlled clean manner",
          "Scrubbing with dirty reusable swabs until the skin abrades",
          "Applying topical antibiotics instead of clipping",
          "Skipping preparation if the patient has already been bathed",
        ],
        0,
        "Correct. Skin preparation involves controlled clipping and antiseptic preparation."
      ),
    ];
  }

  if (lower.includes("bacteriostatic and bactericidal")) {
    return [
      quiz(
        "What is the difference between bacteriostatic and bactericidal antibacterial drugs?",
        [
          "Bacteriostatic drugs inhibit bacterial growth, whereas bactericidal drugs kill bacteria",
          "Bacteriostatic drugs kill bacteria faster than bactericidal drugs",
          "Bactericidal drugs only work topically",
          "There is no clinically relevant difference between the terms",
        ],
        0,
        "Correct. Bacteriostatic drugs inhibit growth; bactericidal drugs kill bacteria."
      ),
      quiz(
        "Why can this distinction matter clinically?",
        [
          "Because drug selection may depend on infection type, host status, and treatment goals",
          "Because bacteriostatic drugs are always contraindicated",
          "Because bactericidal drugs never cause resistance selection",
          "Because the distinction is purely historical and has no therapeutic relevance",
        ],
        0,
        "Correct. The distinction can influence therapeutic choice in different clinical settings."
      ),
    ];
  }

  if (lower.includes("time- and concentration-dependent bactericidal")) {
    return [
      quiz(
        "Which dosing principle best fits a time-dependent bactericidal drug?",
        [
          "Maintain concentrations above the MIC for an adequate portion of the dosing interval",
          "Aim only for the single highest peak concentration possible",
          "Dose once and wait for complete elimination before redosing",
          "Match the dose only to the route, not the pathogen",
        ],
        0,
        "Correct. Time-dependent drugs rely on maintaining concentrations above the MIC."
      ),
      quiz(
        "Which dosing principle best fits a concentration-dependent bactericidal drug?",
        [
          "Achieve a sufficiently high peak concentration relative to the pathogen",
          "Keep concentrations barely above the MIC continuously",
          "Avoid all peak concentrations",
          "Dose continuously until side effects develop",
        ],
        0,
        "Correct. Concentration-dependent drugs rely more on achieving a high peak concentration."
      ),
    ];
  }

  if (lower.includes("beta-lactam")) {
    return [
      quiz(
        "How do beta-lactam antibacterials interfere with bacterial cell wall synthesis?",
        [
          "They bind penicillin-binding proteins and disrupt peptidoglycan cross-linking",
          "They block ribosomal protein synthesis at the 30S subunit",
          "They directly fragment bacterial DNA",
          "They stop folate synthesis by blocking dihydrofolate reductase",
        ],
        0,
        "Correct. Beta-lactams interfere with bacterial cell wall synthesis by binding PBPs."
      ),
      quiz(
        "Which drug class includes penicillins and cephalosporins?",
        ["Beta-lactams", "Aminoglycosides", "Fluoroquinolones", "Tetracyclines"],
        0,
        "Correct. Penicillins and cephalosporins are beta-lactam antibacterials."
      ),
    ];
  }

  if (lower.includes("amoxicillin") && lower.includes("clavulanic acid")) {
    return [
      quiz(
        "Why is clavulanic acid added to amoxicillin in this combination?",
        [
          "Clavulanic acid inhibits some beta-lactamases and helps protect amoxicillin activity",
          "Clavulanic acid improves renal excretion of amoxicillin only",
          "The combination converts amoxicillin into a bacteriostatic drug",
          "Both drugs act mainly by inhibiting folate synthesis",
        ],
        0,
        "Correct. Clavulanic acid helps overcome some beta-lactamase-mediated resistance."
      ),
      quiz(
        "What is the main role of clavulanic acid in this combination?",
        [
          "Beta-lactamase inhibition",
          "Direct stimulation of neutrophils",
          "Local anaesthesia",
          "Suppression of gastric acid secretion",
        ],
        0,
        "Correct. Clavulanic acid is used mainly as a beta-lactamase inhibitor."
      ),
    ];
  }

  if (lower.includes("nsaids") && lower.includes("osteoarthritis")) {
    return [
      quiz(
        "Which adverse effect is a recognised concern with long-term NSAID use in dogs and cats?",
        [
          "Gastrointestinal, renal, or hepatic toxicity",
          "Universal improvement in cartilage repair",
          "Complete prevention of chronic pain progression",
          "Guaranteed avoidance of all monitoring",
        ],
        0,
        "Correct. Long-term NSAID use can cause important GI, renal, and hepatic adverse effects."
      ),
      quiz(
        "Which non-pharmacological measure is useful in osteoarthritis management?",
        [
          "Weight management and appropriate exercise planning",
          "Strict cage rest for life in all cases",
          "Withholding all activity and environmental support",
          "Stopping all follow-up assessments once medication starts",
        ],
        0,
        "Correct. OA management is often multimodal and includes non-drug measures."
      ),
    ];
  }

  if (lower.includes("tramadol") && lower.includes("paracetamol") && lower.includes("gabapentin")) {
    return [
      quiz(
        "Which drug listed in this ILO is commonly used because of its action on neuropathic pain pathways via calcium channel modulation?",
        ["Gabapentin", "Clavulanic acid", "Midazolam", "Cefalexin"],
        0,
        "Correct. Gabapentin is commonly used in relation to neuropathic pain mechanisms."
      ),
      quiz(
        "What is the shared reason these analgesic agents need to be understood mechanistically?",
        [
          "Their differing mechanisms influence when and why each may be chosen clinically",
          "All of them work through exactly the same receptor",
          "They are interchangeable in every patient and pain state",
          "Mechanism is irrelevant if the patient appears lame",
        ],
        0,
        "Correct. Mechanism of action matters because the drugs are not used identically."
      ),
    ];
  }

  if (lower.includes("blood products responsibly")) {
    return [
      quiz(
        "Why do veterinary professionals have a duty to use blood products responsibly?",
        [
          "Blood products are limited biological resources and inappropriate use can harm patients",
          "Blood products are risk free once stored correctly",
          "Every anaemic patient automatically needs a transfusion",
          "Compatibility is irrelevant if the donor appears healthy",
        ],
        0,
        "Correct. Blood products are limited resources and inappropriate use can expose patients to unnecessary risk."
      ),
      quiz(
        "Which principle best reflects responsible use of blood products?",
        [
          "Use the most appropriate product only when there is a clear indication",
          "Choose whole blood by default for every transfusion case",
          "Administer blood before assessing the patient’s needs",
          "Ignore likely complications if the PCV is low",
        ],
        0,
        "Correct. Responsible transfusion practice means using the right product only when indicated."
      ),
    ];
  }

  if (lower.includes("blood products") && lower.includes("indications")) {
    return [
      quiz(
        "Which blood product is most appropriate when oxygen-carrying capacity needs to be improved without giving unnecessary plasma volume?",
        ["Packed red cells", "Platelet-poor plasma", "Cryoprecipitate", "A crystalloid bolus"],
        0,
        "Correct. Packed red cells are used when red cell replacement is needed."
      ),
      quiz(
        "Which product is more appropriate when clotting factor support is needed rather than red cell replacement?",
        ["Plasma", "Packed red cells", "A sedative infusion", "A local anaesthetic block"],
        0,
        "Correct. Plasma is used when coagulation factor support is the main indication."
      ),
    ];
  }

  if (lower.includes("blood types")) {
    return [
      quiz(
        "What is the main risk of ignoring clinically relevant blood types before transfusion?",
        [
          "Potential incompatibility and serious transfusion reactions",
          "Loss of the need for any transfusion monitoring",
          "Automatic failure of blood product storage",
          "Inability to measure packed cell volume",
        ],
        0,
        "Correct. Relevant blood types matter because incompatibility can cause serious reactions."
      ),
      quiz(
        "What is the safest general principle when planning a transfusion in species with important blood group systems?",
        [
          "Check compatibility and blood type relevance before transfusing where appropriate",
          "Assume all first transfusions are risk-free in every species",
          "Choose donor blood by appearance alone",
          "Ignore previous transfusion history",
        ],
        0,
        "Correct. Compatibility assessment is a core transfusion safety principle."
      ),
    ];
  }

  if (lower.includes("transfusion reaction") || lower.includes("monitored for during a transfusion")) {
    return [
      quiz(
        "Which finding during transfusion should raise concern for a transfusion reaction?",
        [
          "Unexpected fever, tachycardia, vomiting, or collapse developing during administration",
          "Steady improvement in perfusion without new clinical signs",
          "A stable heart rate and normal mentation",
          "Expected colour of the blood product in the giving set",
        ],
        0,
        "Correct. New systemic signs developing during transfusion should prompt concern about a reaction."
      ),
      quiz(
        "What should be done first if a transfusion reaction is suspected?",
        [
          "Stop the transfusion and reassess the patient immediately",
          "Increase the transfusion rate to finish the unit faster",
          "Ignore the signs unless the bag is empty",
          "Continue the transfusion and wait for laboratory confirmation",
        ],
        0,
        "Correct. The first response is to stop the transfusion and reassess."
      ),
    ];
  }

  if (lower.includes("triage")) {
    return [
      quiz(
        "What is the first priority in triage of an emergency patient?",
        [
          "Identify and address immediately life-threatening problems",
          "Generate the full final diagnosis before treatment",
          "Complete the discharge instructions",
          "Delay intervention until all laboratory results are available",
        ],
        0,
        "Correct. Triage starts by identifying and stabilising life-threatening problems."
      ),
      quiz(
        "Why is triage important in emergency case management?",
        [
          "It prioritises urgency and helps allocate attention and resources appropriately",
          "It removes the need for reassessment after stabilisation",
          "It guarantees the diagnosis before examination",
          "It replaces the need for monitoring or treatment planning",
        ],
        0,
        "Correct. Triage is about prioritisation and resource allocation according to urgency."
      ),
    ];
  }

  if (lower.includes("problem list")) {
    return [
      quiz(
        "Which item belongs on a clinical problem list rather than the differential diagnosis list?",
        [
          "A recorded abnormality found on history, examination, or testing",
          "A final diagnosis stated before evidence is gathered",
          "A treatment choice made before the problem list exists",
          "A personal opinion unrelated to the case findings",
        ],
        0,
        "Correct. A problem list records the abnormalities, not the explanations for them."
      ),
      quiz(
        "When should a problem list be refined during a case work-up?",
        [
          "Whenever new information changes the relevance, priority, or interpretation of a problem",
          "Only once the final diagnosis is already confirmed",
          "Never, because changing it makes the case less accurate",
          "Only if every earlier problem proves to be normal",
        ],
        0,
        "Correct. A problem list is dynamic and should change as the case information develops."
      ),
    ];
  }

  if (lower.includes("approach a clinical case in a logical and stepwise manner")) {
    return [
      quiz(
        "What is the best first step when approaching a new clinical reasoning case?",
        [
          "Build a structured problem list from the available findings before jumping to conclusions",
          "Choose a treatment plan before defining the problems",
          "Ignore missing information until after discharge",
          "Assume the most dramatic diagnosis is the correct one",
        ],
        0,
        "Correct. Good clinical reasoning starts with a structured problem list and stepwise assessment."
      ),
      quiz(
        "What best demonstrates effective independent learning during a case-based discussion?",
        [
          "Identifying knowledge gaps, checking reliable sources, and feeding back the relevant findings",
          "Waiting for someone else to solve the case before reading around it",
          "Using only memory even when key facts are uncertain",
          "Collecting sources without checking whether they are credible",
        ],
        0,
        "Correct. Independent learning means recognising gaps and using reliable sources to address them."
      ),
    ];
  }

  if (lower.includes("management options of sinusitis associated with dental disease in equines")) {
    return [
      quiz(
        "Why must treatment of sinusitis associated with dental disease address the teeth as well as the sinus?",
        [
          "Because the dental disease may be the primary source of ongoing infection",
          "Because sinus lavage alone always cures the underlying problem",
          "Because equine sinusitis is unrelated to dental pathology",
          "Because dental extraction is contraindicated in all such cases",
        ],
        0,
        "Correct. If the diseased tooth is the source, management must address it."
      ),
      quiz(
        "Which management option may be needed when equine sinusitis is driven by dental disease?",
        [
          "Definitive treatment of the affected tooth alongside sinus management",
          "Thoracocentesis",
          "A caesarean section",
          "A cranial cruciate repair",
        ],
        0,
        "Correct. Dental sinusitis often requires both sinus treatment and treatment of the diseased tooth."
      ),
    ];
  }

  if (lower.includes("post-parturient problems in the bitch")) {
    return [
      quiz(
        "Which condition is a recognised post-parturient problem in the bitch?",
        ["Metritis", "Ruptured cranial cruciate ligament", "Laminitis", "Aural haematoma"],
        0,
        "Correct. Metritis is an important post-parturient problem in the bitch."
      ),
      quiz(
        "What is a key principle when managing a bitch with a post-parturient problem?",
        [
          "Assess both the dam and the neonates while addressing the underlying maternal disorder",
          "Focus only on the puppies and ignore the bitch",
          "Avoid examining the reproductive tract after whelping",
          "Assume all post-parturient discharge is normal and needs no interpretation",
        ],
        0,
        "Correct. Management must consider the bitch, the litter, and the underlying condition."
      ),
    ];
  }

  if (lower.includes("ophthalmoscope")) {
    return [
      quiz(
        "What is the main function of an ophthalmoscope?",
        [
          "To examine internal ocular structures such as the fundus",
          "To measure intraocular pressure directly",
          "To flush the nasolacrimal duct",
          "To stain corneal ulceration",
        ],
        0,
        "Correct. The ophthalmoscope is used to view intraocular structures, especially the fundus."
      ),
      quiz(
        "Which structure is commonly assessed using an ophthalmoscope?",
        ["The retina and optic disc", "The tympanic membrane", "The tracheal carina", "The renal pelvis"],
        0,
        "Correct. Fundic examination includes the retina and optic disc."
      ),
    ];
  }

  if (lower === "define asepsis" || lower.includes("achieving asepsis")) {
    return [
      quiz(
        "What is asepsis?",
        [
          "Prevention or minimisation of contamination by microorganisms",
          "Complete absence of oxygen in tissues",
          "The use of analgesics before surgery",
          "A method of wound closure without sutures",
        ],
        0,
        "Correct. Asepsis means preventing contamination by microorganisms."
      ),
      quiz(
        "Which measure directly contributes to achieving asepsis in surgery?",
        [
          "Appropriate patient preparation and sterile handling of instruments",
          "Using the same gloves for clipping and wound closure",
          "Skipping skin preparation if prophylactic antibiotics are given",
          "Touching sterile instruments after contacting non-sterile surfaces",
        ],
        0,
        "Correct. Achieving asepsis depends on coordinated sterile preparation and handling."
      ),
    ];
  }

  if (lower.includes("prophylactic antimicrobials") && lower.includes("ssi")) {
    return [
      quiz(
        "What is the role of prophylactic antimicrobials in relation to surgical site infections?",
        [
          "To reduce infection risk when used appropriately in the right cases and at the right time",
          "To replace aseptic technique during surgery",
          "To sterilise contaminated tissue after closure",
          "To remove the need for surgical skin preparation",
        ],
        0,
        "Correct. Prophylactic antimicrobials can reduce SSI risk when used appropriately, but they do not replace asepsis."
      ),
      quiz(
        "Which principle best fits appropriate prophylactic antimicrobial use in surgery?",
        [
          "Use them selectively according to procedure risk and timing principles",
          "Give them for every surgery regardless of contamination risk",
          "Delay them until infection is already established",
          "Use them instead of good surgical technique",
        ],
        0,
        "Correct. Prophylactic antimicrobials should be used selectively and appropriately."
      ),
    ];
  }

  if (lower.includes("goals of managing wounds")) {
    return [
      quiz(
        "What is a core goal of wound management?",
        [
          "To promote healing while minimising contamination and further tissue damage",
          "To close every wound immediately regardless of contamination",
          "To prevent granulation tissue from ever forming",
          "To avoid reassessment once a bandage is applied",
        ],
        0,
        "Correct. Good wound management aims to support healing and minimise further harm."
      ),
      quiz(
        "Which factor most influences whether a wound should be closed immediately or managed open initially?",
        [
          "The wound’s contamination, tissue viability, and timing",
          "The colour of the suture material available",
          "Whether the owner prefers a bandage",
          "Whether the lesion is on the left or right side",
        ],
        0,
        "Correct. Closure decisions depend on contamination, viability, and timing."
      ),
    ];
  }

  if (lower.includes("isoflurane") && lower.includes("sevoflurane")) {
    return [
      quiz(
        "Why should inhalation induction not be routine in common domestic species?",
        [
          "It can be stressful, slower, and expose staff and patients to avoidable disadvantages",
          "It always gives a more stable airway than injectable induction",
          "It prevents cardiopulmonary depression completely",
          "It removes the need for premedication in every case",
        ],
        0,
        "Correct. Inhalation induction is generally less desirable because of practical and welfare drawbacks."
      ),
      quiz(
        "What is one important way to limit unwanted physiological effects of isoflurane or sevoflurane?",
        [
          "Support the patient with appropriate monitoring and adjust anaesthetic depth carefully",
          "Avoid monitoring because inhalants are inherently predictable",
          "Use inhalants at the highest vaporiser setting to shorten anaesthesia",
          "Rely on body temperature alone to judge cardiopulmonary status",
        ],
        0,
        "Correct. Careful monitoring and appropriate depth management help limit inhalant adverse effects."
      ),
    ];
  }

  if (lower.includes("induction and maintenance of anaesthesia in dogs, cats and rabbits")) {
    return [
      quiz(
        "What is a key principle when choosing an induction method for anaesthesia?",
        [
          "Match the route and technique to the species, patient temperament, and clinical context",
          "Use the same route in all patients for consistency",
          "Avoid airway planning until after induction is complete",
          "Choose the route based only on drug cost",
        ],
        0,
        "Correct. Induction choices should be tailored to species, handling, and case factors."
      ),
      quiz(
        "Why is correct restraint and positioning important during induction?",
        [
          "It improves safety and helps airway control and drug administration",
          "It removes the need for monitoring",
          "It prevents the need for intubation",
          "It is relevant only in rabbits",
        ],
        0,
        "Correct. Proper restraint and positioning support safe induction and airway management."
      ),
    ];
  }

  if (lower.includes("radiation safety")) {
    return [
      quiz(
        "Which principle best fits good radiation safety during imaging?",
        [
          "Minimise unnecessary exposure using time, distance, shielding, and good technique",
          "Stand as close as possible for every exposure",
          "Repeat images before checking positioning or collimation",
          "Ignore restraint aids if the exposure is short",
        ],
        0,
        "Correct. Radiation safety relies on minimising exposure with appropriate controls."
      ),
      quiz(
        "Why is positioning important for radiation safety as well as image quality?",
        [
          "Good positioning reduces repeat exposures",
          "It eliminates the need for shielding",
          "It removes ionising radiation from the beam",
          "It matters only in ultrasound",
        ],
        0,
        "Correct. Better positioning reduces the need for repeats and therefore reduces exposure."
      ),
    ];
  }

  if (lower.includes("microscopic changes observed in necrotic cells")) {
    return [
      quiz(
        "Which microscopic change is typical of necrosis?",
        [
          "Nuclear pyknosis, karyorrhexis, or karyolysis",
          "Uniform orderly cell shrinkage without inflammation only",
          "Normal chromatin pattern with increased mitosis only",
          "Reversible hydropic change without membrane injury",
        ],
        0,
        "Correct. Necrosis is associated with characteristic nuclear changes such as pyknosis, karyorrhexis, and karyolysis."
      ),
      quiz(
        "Which feature helps distinguish necrosis from apoptosis histologically?",
        [
          "Necrosis is commonly associated with cell swelling and inflammation",
          "Necrosis is always physiologically programmed",
          "Necrosis preserves normal membrane integrity completely",
          "Necrosis produces no tissue reaction",
        ],
        0,
        "Correct. Necrosis is typically associated with membrane damage and inflammation."
      ),
    ];
  }

  if (lower.includes("types of finance used in veterinary business")) {
    return [
      quiz(
        "Which of the following is a form of business finance a veterinary practice might use?",
        ["A bank loan", "A radiographic projection", "A bandage layer", "A cranial nerve reflex"],
        0,
        "Correct. Loans are one recognised source of business finance."
      ),
      quiz(
        "Why does the type of finance matter to a veterinary business?",
        [
          "Different finance types affect cash flow, risk, and cost of funding",
          "All finance options have identical cost and risk",
          "Finance choices do not affect business planning",
          "Business finance is relevant only after insolvency",
        ],
        0,
        "Correct. The structure of finance affects business risk and cash flow."
      ),
    ];
  }

  if (lower.includes("foot trimming crush")) {
    return [
      quiz(
        "What is the main purpose of a foot trimming crush during bovine claw work?",
        [
          "To restrain the cow safely for examination and treatment",
          "To diagnose pregnancy during trimming",
          "To replace the need for analgesia in painful lesions",
          "To prevent all movement of the head only",
        ],
        0,
        "Correct. A trimming crush provides safer restraint for bovine claw procedures."
      ),
      quiz(
        "Why are additional restraint aids and analgesia important during painful foot procedures?",
        [
          "They improve welfare and reduce risk to both the cow and handlers",
          "They are only cosmetic additions to the crush",
          "They remove the need for safe operator positioning",
          "They are used only after the procedure has finished",
        ],
        0,
        "Correct. Good restraint and analgesia improve both welfare and operator safety."
      ),
    ];
  }

  if (lower.includes("anaesthesia in exotic species")) {
    return [
      quiz(
        "Why is anaesthesia often considered higher risk in exotic species than in dogs and cats?",
        [
          "Species differences in physiology, size, airway management, and husbandry can increase risk",
          "Exotic species do not require monitoring during anaesthesia",
          "They always tolerate anaesthetics better than dogs and cats",
          "Anaesthetic drugs cannot be used in exotic species",
        ],
        0,
        "Correct. Exotic species present species-specific physiological and practical challenges."
      ),
      quiz(
        "What is a key principle of anaesthetic planning in exotic species?",
        [
          "Address species-specific physiology and practical management issues explicitly",
          "Use the dog protocol unchanged for all exotics",
          "Avoid planning recovery in advance",
          "Ignore thermal support in small species",
        ],
        0,
        "Correct. Anaesthesia in exotic species must be tailored to the species."
      ),
    ];
  }

  if (lower.includes("hypovolaemic shock") && lower.includes("stabilisation plan")) {
    return [
      quiz(
        "Which finding is most consistent with hypovolaemic shock in an emergency patient?",
        [
          "Poor perfusion with tachycardia, weak pulses, and altered mentation",
          "A normal perfusion profile with no circulatory compromise",
          "Isolated anisocoria without cardiovascular change",
          "A stable patient with no evidence of dehydration or shock",
        ],
        0,
        "Correct. Hypovolaemic shock produces signs of poor perfusion and circulatory compromise."
      ),
      quiz(
        "What is the first aim of a stabilisation plan for hypovolaemic shock?",
        [
          "Restore perfusion while addressing the likely cause",
          "Delay treatment until all diagnostics are complete",
          "Avoid monitoring until after fluids have finished",
          "Treat only the laboratory abnormalities and not the patient",
        ],
        0,
        "Correct. Immediate stabilisation focuses on restoring perfusion and addressing the cause."
      ),
    ];
  }

  if (lower.includes("poultry transport is a welfare concern")) {
    return [
      quiz(
        "Why is transport a welfare concern in poultry?",
        [
          "Birds may experience thermal stress, injury, handling stress, and deprivation during transport",
          "Transport improves welfare in all cases by increasing movement",
          "Birds do not respond to handling or environmental stressors",
          "Transport only affects egg production and not welfare",
        ],
        0,
        "Correct. Poultry transport can expose birds to multiple important welfare stressors."
      ),
      quiz(
        "Which factor is especially important when assessing poultry transport welfare?",
        [
          "Temperature and ventilation conditions during transport",
          "The colour of the transport crates only",
          "Whether the birds were fed exactly two hours earlier",
          "Whether the vehicle travels on a motorway rather than a local road",
        ],
        0,
        "Correct. Thermal environment and ventilation are major determinants of transport welfare."
      ),
    ];
  }

  if (lower.includes("species-friendly approaches to handling and examination")) {
    return [
      quiz(
        "What is a key principle of species-friendly handling in small animals?",
        [
          "Reduce fear and stress by adapting restraint and the environment to the species",
          "Use maximal restraint immediately in every patient",
          "Ignore behavioural signs if the examination is short",
          "Apply the same handling strategy to cats, dogs, and rabbits without change",
        ],
        0,
        "Correct. Species-friendly handling adapts the approach to reduce stress and improve safety."
      ),
      quiz(
        "Why does handling technique matter clinically as well as behaviourally?",
        [
          "Stress can worsen welfare, compromise examination quality, and increase injury risk",
          "Handling technique affects only owner satisfaction",
          "Calm handling is unnecessary once the patient is on the table",
          "Fear responses never alter examination findings",
        ],
        0,
        "Correct. Better handling improves welfare, safety, and the quality of the examination."
      ),
    ];
  }

  if (lower.includes("medicine record keeping") || lower.includes("adverse reactions")) {
    return [
      quiz(
        "Why is medicine record keeping important in production animal practice?",
        [
          "It supports legal compliance, traceability, and responsible medicine use",
          "It is optional if the treatment was successful",
          "It matters only for controlled drugs",
          "It replaces the need for withdrawal periods",
        ],
        0,
        "Correct. Accurate medicine records are essential for traceability and legal compliance."
      ),
      quiz(
        "Why should adverse reactions to medicines be reported?",
        [
          "Reporting improves pharmacovigilance and medicine safety oversight",
          "Reporting is needed only if the medicine is ineffective",
          "Reporting replaces the medical record",
          "Reporting is limited to human medicines",
        ],
        0,
        "Correct. Reporting adverse reactions supports pharmacovigilance."
      ),
    ];
  }

  if (lower.includes("under care")) {
    return [
      quiz(
        "Why is the RCVS 'Under Care' guidance important in prescribing decisions?",
        [
          "It defines the professional basis on which a vet may take responsibility for treatment and prescribing",
          "It is relevant only to imaging referrals",
          "It removes the need for clinical examination in all cases",
          "It applies only to farm animals",
        ],
        0,
        "Correct. 'Under Care' guidance is central to professional prescribing responsibility."
      ),
      quiz(
        "Which statement best fits a vet being appropriately 'Under Care' of an animal?",
        [
          "The vet has sufficient knowledge of the animal or group and accepts responsibility for care",
          "The owner alone decides whether professional responsibility exists",
          "Any previous contact with the practice is always sufficient",
          "It is irrelevant to prescribing decisions",
        ],
        0,
        "Correct. Being 'Under Care' means the vet has enough relevant knowledge to take responsibility."
      ),
    ];
  }

  if (lower.includes("three parts of the ear")) {
    return [
      quiz(
        "Which part of the ear contains the cochlea and vestibular apparatus?",
        ["The inner ear", "The middle ear", "The external ear canal", "The pinna only"],
        0,
        "Correct. The cochlea and vestibular apparatus are in the inner ear."
      ),
      quiz(
        "What is the main function of the middle ear?",
        [
          "Transmit sound vibrations from the tympanic membrane to the inner ear",
          "Detect light intensity",
          "Produce cerumen within the pinna",
          "Generate olfactory signals",
        ],
        0,
        "Correct. The middle ear transmits sound via the ossicles."
      ),
    ];
  }

  if (lower.includes("maximum residue limits")) {
    return [
      quiz(
        "What is a maximum residue limit (MRL)?",
        [
          "The legal maximum concentration of a residue permitted in food from treated animals",
          "The highest medicine dose that can be given therapeutically",
          "The minimum dose required for efficacy",
          "The concentration at which a drug becomes bactericidal",
        ],
        0,
        "Correct. An MRL is the legal limit for residues in food products."
      ),
      quiz(
        "Why are MRLs required?",
        [
          "To protect consumers and support safe food production",
          "To increase the speed of growth in food animals",
          "To replace withdrawal periods",
          "To simplify all prescribing decisions to one fixed rule",
        ],
        0,
        "Correct. MRLs are part of consumer safety in the food chain."
      ),
    ];
  }

  if (lower.includes("no effect")) {
    return [
      quiz(
        "What is meant by a 'no effect' limit on human health in residue assessment?",
        [
          "A level at which no adverse effect is expected in people",
          "A residue concentration that improves human health",
          "A level below which no testing is required in animals",
          "A legal limit that applies only to environmental contamination",
        ],
        0,
        "Correct. The concept refers to a level at which no adverse effect is expected in humans."
      ),
      quiz(
        "Why is understanding the 'no effect' concept important in food safety?",
        [
          "It underpins how acceptable residue exposure is judged for consumers",
          "It determines whether a drug is effective in the patient",
          "It is used only to calculate anaesthetic doses",
          "It replaces the need for withdrawal periods and MRLs",
        ],
        0,
        "Correct. The concept helps underpin consumer residue safety assessment."
      ),
    ];
  }

  if (lower.includes("pheromones")) {
    return [
      quiz(
        "Why can pheromones be relevant in veterinary practice?",
        [
          "They may influence stress-related behaviour and handling responses",
          "They replace analgesia in painful conditions",
          "They sterilise the clinical environment",
          "They eliminate the need for behavioural assessment",
        ],
        0,
        "Correct. Pheromones may be useful in behavioural and stress-management contexts."
      ),
      quiz(
        "In practice, pheromone-based products are most likely to be used as:",
        [
          "Adjuncts to reduce stress alongside broader handling and environmental strategies",
          "Standalone substitutes for all clinical restraint",
          "Direct antimicrobial treatments",
          "Diagnostic tools for endocrine disease",
        ],
        0,
        "Correct. Pheromones are adjuncts, not replacements for wider stress-reduction measures."
      ),
    ];
  }

  if (lower.includes("reputable sources of information") && lower.includes("poisonings")) {
    return [
      quiz(
        "Why are reputable information sources important in poisoning cases?",
        [
          "Toxicity, dose thresholds, and management advice can vary by species and toxin",
          "Any internet source is equally reliable in toxicology emergencies",
          "Poisoning management never depends on species differences",
          "Reference sources replace the need to assess the patient",
        ],
        0,
        "Correct. Poisoning advice must be accurate and species-appropriate."
      ),
      quiz(
        "What is the value of using a reputable toxicology source early in a poisoning case?",
        [
          "It helps guide diagnosis, risk assessment, and a rational management plan",
          "It confirms the diagnosis without any case details",
          "It replaces decontamination decisions",
          "It eliminates the need for owner history",
        ],
        0,
        "Correct. Reputable toxicology resources support decision-making early in the case."
      ),
    ];
  }

  if (lower.includes("paraneoplastic")) {
    return [
      quiz(
        "What is a paraneoplastic effect of cancer?",
        [
          "A clinical effect caused indirectly by the tumour rather than by local tumour mass alone",
          "A tumour that spreads only within one organ",
          "Any swelling directly caused by the primary mass",
          "A benign response to surgical removal",
        ],
        0,
        "Correct. Paraneoplastic effects are indirect systemic effects of neoplasia."
      ),
      quiz(
        "Why are paraneoplastic effects clinically important?",
        [
          "They can significantly affect the patient even when the tumour is not causing local compression",
          "They occur only after chemotherapy starts",
          "They are never useful diagnostically",
          "They matter only in human oncology",
        ],
        0,
        "Correct. Paraneoplastic syndromes can strongly influence presentation and management."
      ),
    ];
  }

  if (lower.includes("proprioception is tested during the neurological examination")) {
    return [
      quiz(
        "During a paw replacement test, what finding most strongly indicates a proprioceptive deficit?",
        [
          "Delayed correction of an abnormally placed paw",
          "A normal prompt paw replacement response",
          "An increased heart rate during handling",
          "Blinking when light is shone into the eye",
        ],
        0,
        "Correct. Delayed paw correction is consistent with a proprioceptive deficit."
      ),
      quiz(
        "Why is proprioception tested during the neurological examination?",
        [
          "To assess conscious limb position sense and the pathways that carry it",
          "To measure renal concentrating ability",
          "To replace assessment of gait and posture",
          "To diagnose ocular disease directly",
        ],
        0,
        "Correct. Proprioceptive testing evaluates body position awareness pathways."
      ),
    ];
  }

  if (lower.includes("postural reactions are tested during the neurological examination")) {
    return [
      quiz(
        "What do postural reaction tests primarily assess?",
        [
          "Integrated sensory and motor pathway function needed for normal limb placement",
          "Only lower airway gas exchange",
          "Renal tubular function",
          "Coagulation factor activity alone",
        ],
        0,
        "Correct. Postural reactions assess integrated neurological function needed for normal placement."
      ),
      quiz(
        "If a postural reaction deficit is found, what is its main clinical value?",
        [
          "It helps neurolocalise the lesion",
          "It confirms the histological diagnosis immediately",
          "It makes cranial nerve assessment unnecessary",
          "It proves the patient is painful rather than neurological",
        ],
        0,
        "Correct. Postural reaction deficits help localise lesions within the nervous system."
      ),
    ];
  }

  if (lower.includes("acute pain may be quantified")) {
    return [
      quiz(
        "What is the best way to quantify acute pain in veterinary patients?",
        [
          "Use validated species-appropriate pain scoring tools and repeat assessments over time",
          "Judge pain from vocalisation alone",
          "Use the same score sheet for every species without adjustment",
          "Assume quiet animals are pain free",
        ],
        0,
        "Correct. Acute pain should be assessed with validated, species-appropriate tools and repeated reassessment."
      ),
      quiz(
        "Why must acute pain scoring tools be species-appropriate?",
        [
          "Different species express pain differently, so the scoring system must match those behaviours",
          "Pain physiology is absent in some species",
          "Only horses can be pain scored reliably",
          "A feline scale always transfers directly to dogs and cattle",
        ],
        0,
        "Correct. Behavioural expression of pain differs across species."
      ),
    ];
  }

  if (lower.includes("species specific considerations for anaesthesia in small mammals, reptiles and birds")) {
    return [
      quiz(
        "Which factor is an important species-specific anaesthetic consideration in many exotic patients?",
        [
          "Thermoregulation and species-specific airway or respiratory physiology",
          "Assuming the dog anaesthetic plan applies unchanged",
          "Avoiding all monitoring because the patients are small",
          "Using one recovery protocol regardless of species",
        ],
        0,
        "Correct. Exotic species often need explicit planning for temperature, airway, and respiratory differences."
      ),
      quiz(
        "Why must anaesthetic planning differ between small mammals, reptiles, and birds?",
        [
          "Because physiology and practical anaesthetic challenges differ markedly between these groups",
          "Because only birds can be intubated safely",
          "Because reptiles never need thermal support",
          "Because small mammals do not require recovery planning",
        ],
        0,
        "Correct. Anaesthetic planning must reflect species-group differences in physiology and handling."
      ),
    ];
  }

  if (lower.includes("apply this information to case examples to create logical treatment and diagnostic plans for emergency cases")) {
    return [
      quiz(
        "What should come first when building an emergency treatment and diagnostic plan from a case presentation?",
        [
          "Identify and stabilise immediate life-threatening problems before lower-priority diagnostics",
          "Choose the full diagnostic panel before assessing perfusion",
          "Discharge planning before initial examination",
          "Sedation of every patient regardless of status",
        ],
        0,
        "Correct. Emergency planning starts with stabilisation priorities."
      ),
      quiz(
        "Which principle best guides diagnostic planning in an emergency case?",
        [
          "Choose tests that are relevant to the stabilised patient and likely differentials",
          "Run every available test before triage",
          "Ignore the patient’s current instability",
          "Base the plan only on the most unusual differential",
        ],
        0,
        "Correct. Diagnostics should be prioritised around stability and the likely case direction."
      ),
    ];
  }

  if (lower.includes("haematology, biochemistry, and urinalysis") && lower.includes("differential diagnoses")) {
    return [
      quiz(
        "Why must haematology, biochemistry, and urinalysis be interpreted together with pathophysiology?",
        [
          "Because laboratory abnormalities only become clinically meaningful when linked to disease mechanisms",
          "Because numbers alone always identify the diagnosis",
          "Because urinalysis is unrelated to differential diagnosis",
          "Because pathophysiology matters only after treatment starts",
        ],
        0,
        "Correct. Interpretation depends on linking results to disease processes."
      ),
      quiz(
        "What is the next step after recognising a clinically important laboratory abnormality?",
        [
          "Use it to refine differentials and select appropriate further tests",
          "Ignore the rest of the dataset",
          "Assume one abnormality proves a final diagnosis",
          "Treat without revising the problem list",
        ],
        0,
        "Correct. Abnormalities should guide the differential list and next diagnostics."
      ),
    ];
  }

  if (lower.includes("how to check each breathing system before use")) {
    return [
      quiz(
        "What is the purpose of checking a breathing system before anaesthesia?",
        [
          "To identify leaks, obstruction, or assembly problems before the patient is connected",
          "To determine ASA classification",
          "To replace patient monitoring during anaesthesia",
          "To calculate fluid deficits",
        ],
        0,
        "Correct. Breathing systems are checked to catch faults before use."
      ),
      quiz(
        "Which fault is especially important to detect during a breathing-system check?",
        [
          "A leak or obstruction that could compromise ventilation",
          "A missing orthopaedic implant",
          "A heart murmur",
          "A urinary catheter blockage",
        ],
        0,
        "Correct. Leaks and obstructions are key hazards."
      ),
    ];
  }

  if (lower.includes("risks associated with anaesthesia in exotic species")) {
    return [
      quiz(
        "Which factor contributes to the higher anaesthetic risk often seen in exotic species?",
        [
          "Species-specific physiological and airway challenges",
          "Guaranteed ease of monitoring in all exotic patients",
          "Uniform response to anaesthetic drugs across all taxa",
          "Absence of temperature-related complications",
        ],
        0,
        "Correct. Exotic patients often present species-specific physiological and airway challenges."
      ),
      quiz(
        "Why is peri-anaesthetic thermal support especially important in many exotic patients?",
        [
          "Many are small or physiologically vulnerable to heat loss or thermal instability",
          "Thermal support is relevant only in dogs and cats",
          "Exotic species never become hypothermic under anaesthesia",
          "Temperature does not influence recovery quality",
        ],
        0,
        "Correct. Thermal instability is an important anaesthetic consideration in many exotic species."
      ),
    ];
  }

  if (lower.includes("canine prostatic disease")) {
    return [
      quiz(
        "Which differential should be considered in a dog with prostatic enlargement?",
        ["Benign prostatic hyperplasia", "Equine sinusitis", "Pyometra", "Laminitis"],
        0,
        "Correct. Benign prostatic hyperplasia is a common cause of prostatic enlargement in dogs."
      ),
      quiz(
        "What is an important first step in approaching a dog with suspected prostatic enlargement?",
        [
          "Use history, examination, and appropriate imaging or sampling to define the cause",
          "Assume neoplasia without further assessment",
          "Treat all cases identically without diagnosis",
          "Ignore urinary and reproductive signs",
        ],
        0,
        "Correct. Prostatic enlargement requires a structured diagnostic approach."
      ),
    ];
  }

  if (lower.includes("knowledge of pyometra")) {
    return [
      quiz(
        "What is the definitive treatment for most bitches with pyometra when the patient is stable enough for surgery?",
        ["Ovariohysterectomy", "Thoracocentesis", "Dental extraction", "Cranial cruciate repair"],
        0,
        "Correct. Ovariohysterectomy is the definitive treatment in most cases."
      ),
      quiz(
        "Why must pyometra treatment planning include stabilisation as well as definitive management?",
        [
          "Because these patients may be systemically ill, dehydrated, or septic",
          "Because pyometra affects only the behaviour of the patient",
          "Because surgery is never indicated",
          "Because antibiotics alone always cure the condition",
        ],
        0,
        "Correct. Pyometra can cause major systemic illness, so stabilisation matters."
      ),
    ];
  }

  if (lower.includes("caesarian section")) {
    return [
      quiz(
        "Which circumstance is an indication for caesarean section in a reproductive case?",
        ["Obstructive dystocia preventing normal delivery", "Routine vaccination", "Otitis externa", "Stable chronic lameness"],
        0,
        "Correct. Caesarean section is indicated in obstructive or otherwise non-resolving dystocia."
      ),
      quiz(
        "Why must the consequences of caesarean section be considered during treatment planning?",
        [
          "Because the decision affects both maternal and neonatal outcome",
          "Because it is a procedure with no effect on the neonates",
          "Because caesarean section removes the need for maternal assessment",
          "Because postoperative care is unnecessary after delivery",
        ],
        0,
        "Correct. Caesarean section planning must consider both the dam and the offspring."
      ),
    ];
  }

  if (lower.includes("ventricular myocardial hypertrophy")) {
    return [
      quiz(
        "Which morphological pattern is most typical of concentric ventricular hypertrophy?",
        [
          "Thickened ventricular wall with a relatively reduced chamber lumen",
          "Thin ventricular wall with marked dilation only",
          "Normal wall thickness with atrial rupture",
          "Replacement of myocardium by cartilage",
        ],
        0,
        "Correct. Concentric hypertrophy typically produces a thicker wall and smaller chamber."
      ),
      quiz(
        "Which condition classically promotes concentric rather than eccentric ventricular hypertrophy?",
        ["Pressure overload such as systemic hypertension", "Severe valvular regurgitation causing volume overload", "Acute haemorrhage", "Pneumothorax"],
        0,
        "Correct. Pressure overload is classically associated with concentric hypertrophy."
      ),
    ];
  }

  if (lower.includes("maladaptive changes") && lower.includes("myocardium")) {
    return [
      quiz(
        "What is a potential maladaptive consequence of prolonged pathological myocardial hypertrophy?",
        [
          "Reduced compliance with impaired filling and eventual heart failure",
          "Permanent improvement in myocardial efficiency",
          "Loss of all cardiac electrical activity immediately",
          "Conversion of myocardium into smooth muscle",
        ],
        0,
        "Correct. Prolonged hypertrophy can impair compliance and promote failure."
      ),
      quiz(
        "Why can pathological hypertrophy become harmful over time?",
        [
          "Compensatory changes may eventually impair perfusion, relaxation, and function",
          "Hypertrophy always improves cardiac output indefinitely",
          "The myocardium stops responding to preload completely",
          "It prevents arrhythmias from occurring",
        ],
        0,
        "Correct. Pathological hypertrophy may begin as compensation but can become maladaptive."
      ),
    ];
  }

  if (lower.includes("normal brain anatomy to pathological brain anatomy")) {
    return [
      quiz(
        "What is the value of knowing normal brain anatomy when interpreting pathological anatomy?",
        [
          "You need to recognise what is abnormal by comparing it with normal structure and relationships",
          "Normal anatomy is irrelevant once disease is present",
          "Only histology matters in all brain lesions",
          "Brain pathology can be interpreted without localisation",
        ],
        0,
        "Correct. Pathology can only be recognised properly when normal anatomy is understood."
      ),
      quiz(
        "A lesion affecting the cerebellum would most likely alter which function?",
        ["Coordination of movement", "Urine production", "Coagulation factor synthesis", "Bile secretion"],
        0,
        "Correct. The cerebellum is important for coordination."
      ),
    ];
  }

  if (lower.includes("anatomy knowledge to clinical scenarios")) {
    return [
      quiz(
        "What is the main clinical use of neuroanatomy in neurological case assessment?",
        [
          "It supports lesion localisation and interpretation of deficits",
          "It is useful only in cadaver practicals",
          "It removes the need for a neurological examination",
          "It applies only to normal animals",
        ],
        0,
        "Correct. Clinical neuroanatomy is fundamental to lesion localisation."
      ),
      quiz(
        "What is the main clinical use of neuroanatomical localisation?",
        [
          "To identify the likely site of dysfunction before choosing differentials and tests",
          "To replace all diagnostic imaging",
          "To confirm the final aetiology immediately",
          "To avoid performing a physical examination",
        ],
        0,
        "Correct. Localisation identifies where the lesion is likely to be."
      ),
    ];
  }

  if (lower.includes("physical condition, welfare and nutritional status")) {
    return [
      quiz(
        "Why are standardised scoring techniques useful in herd health assessment?",
        [
          "They allow consistent benchmarking and comparison over time or between groups",
          "They replace direct observation of animals",
          "They are useful only for individual pets",
          "They make legal compliance irrelevant",
        ],
        0,
        "Correct. Standardised scoring supports consistent herd-level comparison."
      ),
      quiz(
        "What is a main reason to assess body condition and welfare systematically in a herd?",
        [
          "To identify management problems and advise on good husbandry and feeding",
          "To diagnose every disease without further investigation",
          "To avoid using any population-level data",
          "To replace veterinary examination of individual sick animals",
        ],
        0,
        "Correct. Systematic scoring helps identify herd-level management and welfare issues."
      ),
    ];
  }

  if (lower.includes("population principles in compliance with legal regulations")) {
    return [
      quiz(
        "Why do herd health recommendations need to account for legal and economic realities?",
        [
          "Because practical population medicine has to work within regulation and real farm constraints",
          "Because legal rules are separate from herd health decision-making",
          "Because economics never influence animal welfare decisions",
          "Because population medicine ignores stakeholders",
        ],
        0,
        "Correct. Effective herd health advice must be practical, lawful, and economically realistic."
      ),
      quiz(
        "What is a key goal of applying population principles to herd health?",
        [
          "Improve health and welfare outcomes at group level, not just in one animal",
          "Replace all attention to individual cases",
          "Avoid benchmarking or surveillance data",
          "Focus only on treatment rather than prevention",
        ],
        0,
        "Correct. Population medicine aims to improve outcomes across the group."
      ),
    ];
  }

  if (lower.includes("clinical signs of canine infectious respiratory disease complex") || lower.includes("leptospirosis") || lower.includes("parvovirus") || lower.includes("distemper") || lower.includes("adenovirus")) {
    return [
      quiz(
        "Which disease listed in this ILO is classically associated with severe haemorrhagic gastroenteritis in dogs?",
        ["Canine parvovirus", "Canine adenovirus type 2", "Distemper affecting enamel only", "CIRD as a whole syndrome"],
        0,
        "Correct. Parvovirus is classically associated with severe haemorrhagic gastroenteritis."
      ),
      quiz(
        "Which syndrome in dogs commonly presents with cough and is often multi-agent in origin?",
        ["Canine infectious respiratory disease complex", "Pyometra", "Intervertebral disc disease", "Pancreatitis"],
        0,
        "Correct. CIRD is a multi-agent respiratory syndrome."
      ),
    ];
  }

  if (lower.includes("prevention and management of infectious diseases in dogs")) {
    return [
      quiz(
        "Which measure is central to prevention of many important infectious diseases in dogs?",
        ["Vaccination and appropriate infection control", "Avoiding all diagnostic testing", "Treating every case with corticosteroids", "Ignoring isolation of infectious patients"],
        0,
        "Correct. Prevention often relies on vaccination and infection-control measures."
      ),
      quiz(
        "Why is isolation important in some canine infectious disease cases?",
        [
          "It helps reduce transmission to other susceptible animals",
          "It accelerates viral mutation",
          "It replaces supportive care",
          "It is needed only once the animal has recovered",
        ],
        0,
        "Correct. Isolation can be important for infection control."
      ),
    ];
  }

  if (lower.includes("behaviour problems in dogs and cats") || lower.includes("aggressive behaviour")) {
    return [
      quiz(
        "When managing a small animal behaviour case, what is the first priority if aggression is a concern?",
        [
          "Safety of people and animals involved",
          "Choosing long-term medication before assessing triggers",
          "Ignoring owner observations",
          "Assuming all aggression is dominance-related",
        ],
        0,
        "Correct. Immediate safety is the first priority in aggressive behaviour cases."
      ),
      quiz(
        "When should a behaviour case be referred?",
        [
          "When the problem is complex, high risk, or beyond the clinician’s competence or available resources",
          "Only after every first-aid option has failed over many months",
          "Never, because referral has no role in behaviour medicine",
          "Only if the owner requests sedation",
        ],
        0,
        "Correct. Behaviour referral is appropriate in complex or high-risk cases."
      ),
    ];
  }

  if (lower.includes("pseudocyesis in bitches")) {
    return [
      quiz(
        "Which clinical feature is consistent with pseudocyesis in a bitch?",
        [
          "Maternal behaviour and mammary development without true pregnancy",
          "Purulent vaginal discharge with systemic illness as the defining feature",
          "A congenital cardiac murmur",
          "Severe upper motor neuron paresis",
        ],
        0,
        "Correct. Pseudocyesis commonly involves maternal behaviour and mammary changes without pregnancy."
      ),
      quiz(
        "What is a key management principle for pseudocyesis?",
        [
          "Base treatment on severity and clinical impact, not on assuming every case needs surgery",
          "Treat every case as pyometra until proven otherwise",
          "Use prophylactic antibiotics in all cases",
          "Ignore recurrence risk in future cycles",
        ],
        0,
        "Correct. Management depends on severity and the specific clinical circumstances."
      ),
    ];
  }

  if (lower.includes("management of fertility in dogs and cats")) {
    return [
      quiz(
        "Which is a medical option that may be relevant to fertility management in dogs or cats?",
        ["Hormonal manipulation in an appropriate clinical context", "Thoracocentesis", "Splenectomy", "Dental scaling"],
        0,
        "Correct. Medical fertility management may involve appropriate hormonal options."
      ),
      quiz(
        "What must be considered when choosing a medical fertility-management option?",
        [
          "Species, indication, adverse effects, and future breeding plans",
          "Only the shortest possible dosing schedule",
          "Whether the patient is easy to restrain",
          "Whether the owner prefers tablets to liquids",
        ],
        0,
        "Correct. Fertility-management choices depend on species, indication, risks, and breeding goals."
      ),
    ];
  }

  if (lower.includes("lambing and neonatal lambs") || lower.includes("hypothermia in lambs")) {
    return [
      quiz(
        "Why is hypothermia especially important in neonatal lambs?",
        [
          "It can rapidly become life-threatening and is closely linked to poor neonatal management or energy deficit",
          "It occurs only in adult sheep after transport",
          "It is unrelated to colostrum intake or environmental exposure",
          "It has no effect on survival if the lamb is standing",
        ],
        0,
        "Correct. Hypothermia is a major neonatal problem in lambs and can rapidly become life-threatening."
      ),
      quiz(
        "What is a key component of good neonatal lamb management?",
        [
          "Prompt attention to warmth, feeding, and colostrum intake",
          "Withholding milk until body temperature falls",
          "Delaying all intervention until the ewe seeks assistance",
          "Separating every lamb from the ewe immediately after birth",
        ],
        0,
        "Correct. Early warmth, feeding, and colostrum management are central to neonatal care."
      ),
    ];
  }

  if (lower.includes("common neonatal veterinary conditions")) {
    return [
      quiz(
        "What is the value of recognising common differentials in neonatal disease?",
        [
          "It helps target treatment, prevention, and control appropriately",
          "It removes the need for examination of the neonate",
          "It proves every neonatal illness is infectious",
          "It makes maternal factors irrelevant",
        ],
        0,
        "Correct. Differential diagnosis guides both treatment and control strategy."
      ),
      quiz(
        "Why are risk factors important in neonatal disease control?",
        [
          "Because prevention depends on understanding the conditions that predispose to disease",
          "Because risk factors matter only after treatment has failed",
          "Because neonatal disease is never influenced by management",
          "Because all neonatal cases are managed the same way",
        ],
        0,
        "Correct. Understanding risk factors helps with prevention and control."
      ),
    ];
  }

  if (lower.includes("thyroidectomy")) {
    return [
      quiz(
        "Which structure is a key surgical concern during thyroidectomy?",
        [
          "The parathyroid glands and surrounding neurovascular structures",
          "The cranial cruciate ligament",
          "The ileocaecocolic junction",
          "The common calcanean tendon",
        ],
        0,
        "Correct. Thyroidectomy requires attention to adjacent parathyroid and neurovascular structures."
      ),
      quiz(
        "Why does surgical planning matter in thyroidectomy?",
        [
          "Because approach and tissue handling influence complications and endocrine outcome",
          "Because thyroid surgery has no important adjacent structures",
          "Because the procedure is identical in all species and patients",
          "Because postoperative monitoring is unnecessary",
        ],
        0,
        "Correct. Surgical planning is important because of the anatomy and potential complications."
      ),
    ];
  }

  if (lower.includes("endocrine and splenic pathology")) {
    return [
      quiz(
        "Why is a differential diagnosis list important in endocrine and splenic pathology?",
        [
          "Different endocrine and splenic disorders can present similarly but require different management",
          "Because endocrine disease is always diagnosed from history alone",
          "Because splenic pathology never needs imaging or sampling",
          "Because all splenic masses are treated identically",
        ],
        0,
        "Correct. Differential diagnosis matters because endocrine and splenic presentations may overlap."
      ),
      quiz(
        "Which investigation is often relevant when working up splenic pathology?",
        [
          "Diagnostic imaging such as ultrasound",
          "Fundic examination with an ophthalmoscope only",
          "A patellar reflex assessment",
          "A lameness nerve block",
        ],
        0,
        "Correct. Imaging is commonly important in assessing splenic disease."
      ),
    ];
  }

  if (lower.includes("damnit v") || lower.includes("dAMNIT V".toLowerCase())) {
    return [
      quiz(
        "What is the main value of using DAMNIT V when building a differential list?",
        [
          "It provides a structured framework to consider broad disease categories",
          "It identifies the final diagnosis automatically",
          "It replaces examination findings and case context",
          "It is used only for cardiac disease",
        ],
        0,
        "Correct. DAMNIT V helps structure differential diagnosis thinking."
      ),
      quiz(
        "Why should the investigation plan be contextually appropriate as well as thorough?",
        [
          "Because testing should be prioritised according to likely differentials, urgency, and case context",
          "Because all cases should have the full test list regardless of context",
          "Because treatment should begin before any prioritisation",
          "Because only one test is ever required in LUTD cases",
        ],
        0,
        "Correct. A good plan balances likelihood, urgency, and practical context."
      ),
    ];
  }

  if (lower.includes("contextually appropriate treatment plan")) {
    return [
      quiz(
        "What makes a treatment plan contextually appropriate?",
        [
          "It fits the likely diagnosis, severity, patient needs, and real-world case constraints",
          "It uses the most aggressive therapy available in all cases",
          "It ignores owner circumstances completely",
          "It is chosen before a problem list is made",
        ],
        0,
        "Correct. A contextually appropriate plan must fit the patient and the case circumstances."
      ),
      quiz(
        "Why should treatment planning follow prioritised clinical reasoning?",
        [
          "Because the most urgent and relevant problems should guide immediate management",
          "Because all problems are equally urgent",
          "Because treatment should be randomised to avoid bias",
          "Because lower urinary tract disease never needs stabilisation decisions",
        ],
        0,
        "Correct. Management should reflect the most urgent and relevant clinical problems."
      ),
    ];
  }

  if (lower.includes("animal abuse") && lower.includes("recognition")) {
    return [
      quiz(
        "What is a key reason vets must recognise possible animal abuse?",
        [
          "Because recognising non-accidental injury is part of protecting animal welfare",
          "Because abuse concerns are handled only by police and never by vets",
          "Because suspicious injuries are always accidental until proven otherwise",
          "Because welfare legislation does not apply in abuse cases",
        ],
        0,
        "Correct. Recognising possible abuse is part of the vet’s welfare role."
      ),
      quiz(
        "Which feature may raise concern for non-accidental injury?",
        [
          "An injury pattern that does not fit the history given",
          "A consistent history with a plausible accidental mechanism",
          "A normal clinical examination",
          "A routine vaccination record",
        ],
        0,
        "Correct. Discrepancy between injury pattern and history can raise concern."
      ),
    ];
  }

  if (lower.includes("welfare legislation") && lower.includes("suspected animal abuse")) {
    return [
      quiz(
        "Why is welfare legislation relevant in suspected animal abuse cases?",
        [
          "It frames the legal duties and thresholds relevant to protection and reporting",
          "It is separate from abuse recognition in practice",
          "It applies only to farmed species",
          "It has no bearing on veterinary documentation",
        ],
        0,
        "Correct. Welfare legislation underpins action and responsibility in suspected abuse cases."
      ),
      quiz(
        "What is an important step when abuse is suspected?",
        [
          "Document findings carefully and act within legal and professional guidance",
          "Alter the record to fit the owner’s account",
          "Avoid recording injuries until the case is confirmed in court",
          "Ignore welfare concerns unless there is a conviction already",
        ],
        0,
        "Correct. Careful documentation and lawful action are essential."
      ),
    ];
  }

  if (lower.includes("drugs work and the rationale for their use")) {
    return [
      quiz(
        "Why does understanding the mechanism of a cardiac drug matter clinically?",
        [
          "Mechanism helps explain when the drug is useful and what effect it should have",
          "Mechanism has no bearing on therapeutic choice",
          "All cardiac drugs work in the same way",
          "Rationale matters only after treatment has failed",
        ],
        0,
        "Correct. Mechanism of action supports rational drug choice."
      ),
      quiz(
        "What is the main reason to match a cardiac drug to the specific disease process?",
        [
          "Different pathophysiological problems require different therapeutic targets",
          "Every heart disease is treated with the same drug combination",
          "Drug choice should be based only on tablet size",
          "Cardiac drugs are chosen independently of diagnosis",
        ],
        0,
        "Correct. Therapy should match the underlying pathophysiology."
      ),
    ];
  }

  if (lower.includes("environmental impact of commonly used drugs")) {
    return [
      quiz(
        "Why should the environmental impact of veterinary drugs be considered?",
        [
          "Drug residues and disposal can affect wider ecosystems and antimicrobial stewardship",
          "Environmental impact is irrelevant once a drug is licensed",
          "Only human medicines can affect the environment",
          "Environmental considerations replace patient care",
        ],
        0,
        "Correct. Veterinary medicines can have environmental effects beyond the patient."
      ),
      quiz(
        "Which action best reduces avoidable environmental impact of medicines?",
        [
          "Use and dispose of drugs responsibly according to guidance",
          "Discard all unused drugs in general waste or drains",
          "Prescribe larger quantities than needed to reduce ordering frequency",
          "Ignore residue considerations once treatment ends",
        ],
        0,
        "Correct. Responsible use and disposal help reduce environmental impact."
      ),
    ];
  }

  if (lower.includes("mucolytics")) {
    return [
      quiz(
        "What is the main therapeutic aim of a mucolytic?",
        [
          "To reduce mucus viscosity and improve clearance",
          "To suppress cardiac output",
          "To prevent all coughing regardless of cause",
          "To dilate the pupils",
        ],
        0,
        "Correct. Mucolytics aim to make mucus easier to clear."
      ),
      quiz(
        "When are mucolytics most clinically relevant?",
        [
          "When excessive or tenacious airway mucus is part of the problem",
          "For every sneezing patient regardless of mucus production",
          "Only in cases of lower motor neuron disease",
          "Only as sedatives during imaging",
        ],
        0,
        "Correct. Mucolytics are used when problematic mucus is part of the disease process."
      ),
    ];
  }

  if (lower.includes("bronchodilators") || lower.includes("antitussives") || lower.includes("expectorants")) {
    return [
      quiz(
        "Which class of drug is intended to widen the airways?",
        ["Bronchodilators", "Antitussives", "Expectorants", "Mucolytics only"],
        0,
        "Correct. Bronchodilators widen the airways."
      ),
      quiz(
        "When is an antitussive most appropriate?",
        [
          "When cough suppression is desirable and the cough is non-productive or harmful",
          "Whenever any lower airway mucus needs to be cleared",
          "As the first choice in severe dyspnoea caused by airway obstruction",
          "To replace investigation of the cause of cough",
        ],
        0,
        "Correct. Antitussives are used selectively when cough suppression is appropriate."
      ),
    ];
  }

  if (lower.includes("dyspnoea")) {
    return [
      quiz(
        "What is the first priority when managing a patient presenting with dyspnoea?",
        [
          "Stabilise the patient and minimise respiratory stress",
          "Perform exhaustive diagnostics before any intervention",
          "Delay oxygen supplementation until radiographs are complete",
          "Assume the cause is cardiac without assessment",
        ],
        0,
        "Correct. Respiratory emergencies require prompt stabilisation."
      ),
      quiz(
        "Why is a logical differential list important in a dyspnoeic patient?",
        [
          "Different respiratory emergencies need different immediate priorities and tests",
          "All dyspnoeic patients are managed identically",
          "Differentials are useful only after recovery",
          "Dyspnoea does not require prioritised reasoning",
        ],
        0,
        "Correct. Different causes of dyspnoea require different management choices."
      ),
    ];
  }

  if (lower.includes("aortic stenosis") || lower.includes("pulmonic stenosis") || lower.includes("patent ductus arteriosus")) {
    return [
      quiz(
        "Which congenital cardiac disease is classically associated with a continuous 'machinery' murmur?",
        ["Patent ductus arteriosus", "Pulmonic stenosis", "Aortic stenosis", "Mitral valve dysplasia only"],
        0,
        "Correct. PDA is classically associated with a continuous machinery murmur."
      ),
      quiz(
        "Which lesion is characterised by obstruction to outflow from the right ventricle?",
        ["Pulmonic stenosis", "Patent ductus arteriosus", "Aortic stenosis", "Mitral insufficiency only"],
        0,
        "Correct. Pulmonic stenosis obstructs right ventricular outflow."
      ),
    ];
  }

  if (lower.includes("congenital cardiac diseases")) {
    return [
      quiz(
        "What feature should make congenital heart disease more likely in a young dog or cat?",
        [
          "A murmur detected early in life with compatible clinical findings",
          "An acute cough in an otherwise normal geriatric patient",
          "A normal cardiac examination in adulthood",
          "A history limited to intermittent lameness",
        ],
        0,
        "Correct. Early-life murmurs with compatible findings raise suspicion of congenital disease."
      ),
      quiz(
        "Why is recognising common congenital cardiac disease important?",
        [
          "The lesion type affects prognosis, monitoring, and treatment options",
          "All congenital lesions carry the same outlook and management",
          "Congenital disease is only diagnosed post-mortem",
          "Treatment never depends on the lesion identified",
        ],
        0,
        "Correct. Diagnosis matters because different congenital lesions behave differently."
      ),
    ];
  }

  if (lower.includes("myxomatous mitral valve disease")) {
    return [
      quiz(
        "Which murmur location is classically associated with myxomatous mitral valve disease in a dog?",
        ["Left apical systolic murmur", "Right basilar continuous murmur", "Left parasternal diastolic murmur only", "No murmur despite severe regurgitation in all cases"],
        0,
        "Correct. MMVD classically produces a left apical systolic murmur."
      ),
      quiz(
        "What is a common pathophysiological consequence of myxomatous mitral valve disease?",
        [
          "Mitral regurgitation with progressive volume overload of the left heart",
          "Primary outflow obstruction of the pulmonary artery",
          "Loss of all ventricular contractility at onset",
          "Immediate right-to-left shunting in all cases",
        ],
        0,
        "Correct. MMVD causes mitral regurgitation and left-sided volume overload."
      ),
    ];
  }

  if (lower.includes("dilated cardiomyopathy")) {
    return [
      quiz(
        "What is a hallmark feature of dilated cardiomyopathy in dogs?",
        [
          "Poor systolic contractility with ventricular dilation",
          "Marked concentric hypertrophy with preserved chamber size",
          "Primary disease limited to the pericardium",
          "A continuous ductal murmur from birth",
        ],
        0,
        "Correct. DCM is characterised by ventricular dilation and poor systolic function."
      ),
      quiz(
        "Which clinical problem commonly develops in dogs with dilated cardiomyopathy?",
        [
          "Congestive heart failure or arrhythmias",
          "Only isolated upper motor neuron signs",
          "Primary osteoarthritis",
          "Immediate polycythaemia in every case",
        ],
        0,
        "Correct. DCM commonly leads to failure and/or arrhythmias."
      ),
    ];
  }

  if (lower.includes("sustainable parasite control") || lower.includes("pasture management") || lower.includes("horse movement patterns")) {
    return [
      quiz(
        "What is a core principle of sustainable parasite control in horses?",
        [
          "Use targeted control measures that reduce unnecessary anthelmintic use",
          "Treat every horse as frequently as possible regardless of risk",
          "Ignore pasture management if drugs are available",
          "Assume all horses carry the same parasite burden",
        ],
        0,
        "Correct. Sustainable control aims to reduce unnecessary drug use while maintaining control."
      ),
      quiz(
        "Why do pasture management and horse movement patterns matter for parasite control?",
        [
          "They influence exposure, transmission, and reinfection risk",
          "They affect only body condition and not parasite challenge",
          "They matter only after resistance has already developed",
          "They replace the need for any monitoring strategy",
        ],
        0,
        "Correct. Management factors strongly influence parasite transmission."
      ),
    ];
  }

  if (lower.includes("indicators of animal welfare") || lower.includes("welfare assessment")) {
    return [
      quiz(
        "Which is an example of a physiological indicator that may contribute to welfare assessment?",
        ["Cortisol concentration", "Coat colour", "Horn shape", "Breed name"],
        0,
        "Correct. Physiological measures such as cortisol may contribute to welfare assessment."
      ),
      quiz(
        "Why must welfare indicators be interpreted carefully rather than in isolation?",
        [
          "Because each indicator has limitations and may be influenced by multiple factors",
          "Because a single indicator always proves welfare state definitively",
          "Because only behavioural indicators are valid",
          "Because welfare cannot be assessed scientifically",
        ],
        0,
        "Correct. Welfare assessment works best when multiple indicators are interpreted together."
      ),
    ];
  }

  if (lower.includes("sterile dressing")) {
    return [
      quiz(
        "Which feature is essential when applying a sterile dressing?",
        [
          "Aseptic handling so the wound surface remains protected from contamination",
          "Maximum bandage tightness regardless of perfusion",
          "Direct hand contact with the sterile pad",
          "Leaving the wound exposed beneath the dressing",
        ],
        0,
        "Correct. The dressing must be applied without contaminating the wound surface."
      ),
      quiz(
        "What is a sterile dressing intended to do on a fresh wound or surgical site?",
        [
          "Protect the site and reduce contamination risk",
          "Replace all need for wound assessment",
          "Sterilise deep tissue permanently",
          "Prevent any dressing change from being needed",
        ],
        0,
        "Correct. A sterile dressing protects the site and helps maintain cleanliness."
      ),
    ];
  }

  if (lower.includes("identify reputable sources of information on veterinary poisonings")) {
    return [
      quiz(
        "Which source is most appropriate when checking toxic dose information in a poisoning case?",
        [
          "A reputable veterinary toxicology reference source",
          "An unverified social media post",
          "A non-veterinary anecdote forum",
          "Any website that appears first in a search result",
        ],
        0,
        "Correct. Toxicology decisions should use reputable veterinary sources."
      ),
      quiz(
        "What is the main benefit of using a reputable toxicology source?",
        [
          "It provides species-relevant information to support accurate risk assessment and management",
          "It replaces the need to know the toxin involved",
          "It makes history-taking unnecessary",
          "It confirms every diagnosis without uncertainty",
        ],
        0,
        "Correct. Good sources support accurate, species-appropriate management."
      ),
    ];
  }

  if (lower.includes("diagnose and create a management plan for a range of common poisonings")) {
    return [
      quiz(
        "What is the first step in planning management for a suspected poisoning case?",
        [
          "Identify the toxin, likely dose, timing, and current clinical status",
          "Give every antidote available immediately",
          "Assume all poisonings are managed the same way",
          "Delay assessment until laboratory confirmation returns",
        ],
        0,
        "Correct. Management depends on toxin, exposure details, and patient status."
      ),
      quiz(
        "Why do poisoning plans differ between species and toxins?",
        [
          "Because toxic dose, metabolism, and treatment priorities vary",
          "Because all toxins behave identically across species",
          "Because decontamination is never relevant",
          "Because supportive care has no role in toxicology",
        ],
        0,
        "Correct. Toxicology management is species- and toxin-specific."
      ),
    ];
  }

  if (lower.includes("physical condition, welfare and nutritional status")) {
    return [
      quiz(
        "What is the value of standardised scoring techniques in herd health work?",
        [
          "They allow consistent benchmarking and comparison over time or between groups",
          "They replace direct observation of animals",
          "They are useful only for companion animals",
          "They make legislation irrelevant",
        ],
        0,
        "Correct. Standardised scoring supports consistent herd-level comparison."
      ),
      quiz(
        "Why should body condition and welfare be assessed systematically in a herd?",
        [
          "To identify management problems and advise on husbandry and feeding",
          "To diagnose every disease without further investigation",
          "To replace all individual examinations",
          "To avoid using population data",
        ],
        0,
        "Correct. Systematic scoring helps identify herd-level management and welfare issues."
      ),
    ];
  }

  if (lower.includes("classify lymphoma")) {
    return [
      quiz(
        "Which parameter is commonly used to classify lymphoma?",
        ["Anatomic distribution and cell phenotype", "Coat colour and body condition", "Heart rate alone", "Urine specific gravity only"],
        0,
        "Correct. Lymphoma classification commonly uses site and cell phenotype among other parameters."
      ),
      quiz(
        "Why does lymphoma classification matter clinically?",
        [
          "It informs prognosis and may influence treatment planning",
          "It has no effect on diagnosis or management",
          "It is relevant only in post-mortem work",
          "It replaces the need for cytology or histopathology",
        ],
        0,
        "Correct. Classification helps with prognosis and management."
      ),
    ];
  }

  if (lower.includes("hypothermia in lambs")) {
    return [
      quiz(
        "Which early management step is important for a hypothermic lamb?",
        [
          "Prompt warming and attention to energy/colostrum support",
          "Delaying intervention until the ewe refuses the lamb",
          "Immediate exercise to generate heat",
          "Withholding feeding until fully mobile",
        ],
        0,
        "Correct. Early warming and support are central in hypothermic lambs."
      ),
      quiz(
        "Why is hypothermia a major neonatal problem in lambs?",
        [
          "It can rapidly become life-threatening and is linked to poor neonatal survival",
          "It matters only after weaning",
          "It is always harmless if the lamb is breathing",
          "It affects only lamb growth months later",
        ],
        0,
        "Correct. Hypothermia is a major immediate threat to neonatal lamb survival."
      ),
    ];
  }

  if (lower.includes("differential diagnosis and management of endocrine and splenic pathology")) {
    return [
      quiz(
        "Why is a differential diagnosis list important in endocrine and splenic pathology?",
        [
          "Different endocrine and splenic disorders can present similarly but require different management",
          "All splenic and endocrine disorders are treated the same way",
          "Differentials are unnecessary once a mass is found",
          "Only histology matters, not clinical reasoning",
        ],
        0,
        "Correct. Differential diagnosis matters because these conditions can overlap in presentation."
      ),
      quiz(
        "Which investigation is often relevant when working up splenic pathology?",
        ["Diagnostic imaging such as ultrasound", "Otoscopy", "Patellar reflex testing", "Nerve block localisation"],
        0,
        "Correct. Imaging is commonly important in splenic work-up."
      ),
    ];
  }

  if (lower.includes("urinary tract disorders") && lower.includes("equids")) {
    return [
      quiz(
        "Which presentation is included within the equine urinary tract disorders covered by this ILO?",
        ["Pigmenturia", "Patent ductus arteriosus", "Sarcoid", "Mastitis"],
        0,
        "Correct. Pigmenturia is one of the urinary presentations listed."
      ),
      quiz(
        "Why must prognosis and management differ between obstructive disease and uncomplicated infection in equine urinary cases?",
        [
          "The underlying pathology and urgency are different",
          "All urinary disorders in equids behave identically",
          "Obstructive disease is never urgent",
          "Infection and obstruction require the same treatment plan in every case",
        ],
        0,
        "Correct. Different urinary disorders have different urgency and management needs."
      ),
    ];
  }

  if (lower.includes("welfare legislation") && lower.includes("suspected animal abuse")) {
    return [
      quiz(
        "What does welfare legislation provide in suspected animal abuse cases?",
        [
          "The legal framework for action, protection, and documentation",
          "A reason to avoid recording findings",
          "A rule that abuse concerns are only police matters",
          "A substitute for clinical examination",
        ],
        0,
        "Correct. Welfare legislation underpins action and responsibility in suspected abuse cases."
      ),
      quiz(
        "Which step is important when abuse is suspected?",
        [
          "Document findings carefully and act within legal and professional guidance",
          "Alter the record to fit the owner’s explanation",
          "Delay recording until a prosecution begins",
          "Ignore welfare concerns until conviction is proven",
        ],
        0,
        "Correct. Careful documentation and lawful action are essential."
      ),
    ];
  }

  if (lower.includes("diagnose and create a management plan for a range of common poisonings")) {
    return [
      quiz(
        "What is the first step in planning management for a suspected poisoning case?",
        [
          "Identify the toxin, likely dose, timing, and current clinical status",
          "Give every antidote available immediately",
          "Assume all poisonings are managed the same way",
          "Delay assessment until laboratory confirmation returns",
        ],
        0,
        "Correct. Management depends on toxin, exposure details, and patient status."
      ),
      quiz(
        "Why do poisoning plans differ between species and toxins?",
        [
          "Because toxic dose, metabolism, and treatment priorities vary",
          "Because all toxins behave identically across species",
          "Because decontamination is never relevant",
          "Because supportive care has no role in toxicology",
        ],
        0,
        "Correct. Toxicology management is species- and toxin-specific."
      ),
    ];
  }

  if (lower.includes("gait generation involves interaction between two motor systems")) {
    return [
      quiz(
        "Which pair of motor systems must interact for normal gait generation?",
        [
          "Upper motor neuron and lower motor neuron systems",
          "Vestibular and olfactory systems",
          "Visual and auditory systems",
          "Endocrine and lymphatic systems",
        ],
        0,
        "Correct. Normal gait depends on UMN control acting through LMNs."
      ),
      quiz(
        "What is the role of the lower motor neuron in gait generation?",
        [
          "It is the final common pathway that directly activates skeletal muscle",
          "It provides cortical planning of movement",
          "It generates only sensory input",
          "It replaces the need for upper motor neuron control",
        ],
        0,
        "Correct. LMNs directly drive skeletal muscle contraction."
      ),
    ];
  }

  if (lower.includes("calculate flows for rebreathing systems") || lower.includes("drug dosages for common anaesthesia drugs")) {
    return [
      quiz(
        "Why must fresh gas flow be calculated correctly for a non-rebreathing system?",
        [
          "Inadequate flow can allow rebreathing and compromise anaesthetic safety",
          "Flow rate affects only the colour of the reservoir bag",
          "Non-rebreathing systems never require calculation",
          "Flow calculation is unrelated to patient size",
        ],
        0,
        "Correct. Non-rebreathing systems require appropriate flow to avoid rebreathing."
      ),
      quiz(
        "What is the most important reason to calculate anaesthetic drug doses accurately?",
        [
          "To avoid underdosing or overdosing the patient",
          "To make monitoring unnecessary",
          "To replace pre-anaesthetic assessment",
          "To ensure all patients receive the same volume",
        ],
        0,
        "Correct. Accurate dose calculation is central to safe anaesthesia."
      ),
    ];
  }

  if (lower.includes("feline infectious agents")) {
    return [
      quiz(
        "Why is a reliable information source important in feline infectious disease management?",
        [
          "Diagnosis and treatment depend on accurate agent-specific information",
          "Any general cat-care source is enough for infectious disease work-up",
          "All feline infectious diseases are managed identically",
          "Reference sources are only useful after treatment fails",
        ],
        0,
        "Correct. Accurate, agent-specific information matters for management."
      ),
      quiz(
        "What should a good reference source help you decide in a feline infectious disease case?",
        [
          "Likely differentials, diagnostics, treatment, and control measures",
          "Only the breed of the patient",
          "Whether the patient should receive orthopaedic surgery",
          "Only the bodyweight conversion to pounds",
        ],
        0,
        "Correct. Good sources support diagnosis, treatment, and control planning."
      ),
    ];
  }

  if (lower.includes("oncology lectures") && lower.includes("case presentations")) {
    return [
      quiz(
        "When applying oncology knowledge to a case presentation, what should come first?",
        [
          "Define the problem list, likely tumour behaviour, and appropriate staging needs",
          "Choose chemotherapy before confirming the tumour type",
          "Assume all masses require the same treatment",
          "Ignore prognosis until after treatment is finished",
        ],
        0,
        "Correct. Oncology case reasoning starts with problem definition and tumour assessment."
      ),
      quiz(
        "Why is staging important in oncology case management?",
        [
          "It affects prognosis and helps guide treatment choices",
          "It replaces histopathology",
          "It is only relevant in equine tumours",
          "It matters only after surgery has been completed",
        ],
        0,
        "Correct. Staging is important for prognosis and treatment planning."
      ),
    ];
  }

  if (lower.includes("gestation period of a cow")) {
    return [
      quiz(
        "What is the approximate gestation length of a cow?",
        ["About 280 days", "About 63 days", "About 150 days", "About 340 days"],
        0,
        "Correct. Bovine gestation is roughly 280 days."
      ),
      quiz(
        "Why is knowing the gestation length important in cattle practice?",
        [
          "It supports breeding management and expected calving-date planning",
          "It is relevant only for slaughter scheduling",
          "It has no use once pregnancy is confirmed",
          "It replaces pregnancy diagnosis",
        ],
        0,
        "Correct. Gestation length matters for breeding and calving management."
      ),
    ];
  }

  if (lower.includes("full physical examination") || lower.includes("rectal examination") || lower.includes("otoscopic examination")) {
    return [
      quiz(
        "What is the purpose of a full physical examination on a teaching dog?",
        [
          "To perform a systematic assessment of the patient rather than focusing on one body system alone",
          "To replace history-taking completely",
          "To identify only orthopaedic abnormalities",
          "To avoid handling the ears and abdomen",
        ],
        0,
        "Correct. A full physical examination is systematic and whole-patient focused."
      ),
      quiz(
        "Which tool is specifically used to examine the ear canal?",
        ["An otoscope", "A laryngoscope", "An ophthalmoscope", "A stethoscope bell"],
        0,
        "Correct. An otoscope is used to examine the ear canal."
      ),
    ];
  }

  if (lower.includes("quantitative and qualitative research")) {
    return [
      quiz(
        "Which feature is more typical of qualitative than quantitative research?",
        [
          "Exploring experiences, meanings, and perspectives in depth",
          "Measuring only numerical outcomes",
          "Relying solely on randomised controlled trials",
          "Using statistics without narrative data",
        ],
        0,
        "Correct. Qualitative research is often used to explore perspectives and experiences."
      ),
      quiz(
        "What is a key similarity between qualitative and quantitative research?",
        [
          "Both require rigorous methods to answer a research question",
          "Both always produce only numerical outputs",
          "Both are limited to laboratory-based studies",
          "Both exclude veterinary clinical questions",
        ],
        0,
        "Correct. Both approaches require rigorous design to answer questions well."
      ),
    ];
  }

  if (lower.includes("qualitative work related to veterinary science")) {
    return [
      quiz(
        "What can qualitative research contribute to veterinary science?",
        [
          "Insight into behaviours, decisions, experiences, and professional practice",
          "Only biochemical reference intervals",
          "Only radiographic measurements",
          "Only drug dosage calculations",
        ],
        0,
        "Correct. Qualitative work can address perspectives and decision-making in veterinary contexts."
      ),
      quiz(
        "Which veterinary topic is well suited to qualitative research?",
        [
          "Owner experiences and decision-making during clinical care",
          "Packed cell volume calculation only",
          "Fresh gas flow calculation only",
          "Bone mineral density from CT slices only",
        ],
        0,
        "Correct. Owner and clinician experiences are classic qualitative topics."
      ),
    ];
  }

  if (lower.includes("surveys, interviews, focus groups, ethnography and content analysis")) {
    return [
      quiz(
        "Which method is primarily used to gather rich individual verbal accounts in qualitative work?",
        ["Interviews", "Packed cell volume measurement", "CT scanning", "ECG recording"],
        0,
        "Correct. Interviews are used to gather detailed verbal accounts."
      ),
      quiz(
        "Why might focus groups be chosen over individual interviews?",
        [
          "They allow discussion and interaction between participants to generate data",
          "They always produce purely numerical outcomes",
          "They remove the need for analysis",
          "They are used only when there is no research question",
        ],
        0,
        "Correct. Focus groups generate data through participant interaction."
      ),
    ];
  }

  if (lower.includes("factors effecting conception rate in sheep") || lower.includes("breeding season")) {
    return [
      quiz(
        "Which factor can strongly influence conception rate in sheep?",
        ["Body condition and nutritional status", "Coat colour alone", "Presence of horns only", "Ear tag number"],
        0,
        "Correct. Nutrition and body condition are important determinants of conception rate."
      ),
      quiz(
        "What advances the breeding season in sheep?",
        [
          "Manipulation of photoperiod and reproductive management",
          "Increasing ambient humidity only",
          "Routine antibiotic use",
          "Foot trimming alone",
        ],
        0,
        "Correct. The breeding season is influenced strongly by photoperiod and management."
      ),
    ];
  }

  if (lower.includes("mastitis") && lower.includes("udder anatomy and physiology")) {
    return [
      quiz(
        "Why is mastitis important beyond individual cow health?",
        [
          "It affects productivity, welfare, and environmental sustainability",
          "It has no effect on milk production",
          "It is relevant only at slaughter",
          "It affects only teat appearance and nothing else",
        ],
        0,
        "Correct. Mastitis has major welfare and production consequences."
      ),
      quiz(
        "Which is a recognised way to classify mastitis?",
        [
          "By clinical presentation and epidemiological pattern",
          "Only by the colour of milk",
          "Only by breed of the cow",
          "Only by body condition score",
        ],
        0,
        "Correct. Mastitis can be classified clinically and epidemiologically."
      ),
    ];
  }

  if (lower.includes("common external tumours of the horse") || lower.includes("reasons for referral of horses with tumours")) {
    return [
      quiz(
        "Which tumour is one of the most common external tumours in horses?",
        ["Sarcoid", "Insulinoma", "Pulmonic stenosis", "Pyometra"],
        0,
        "Correct. Sarcoids are among the common external tumours of horses."
      ),
      quiz(
        "What is a valid reason to refer a horse with a tumour?",
        [
          "The tumour location, behaviour, or treatment complexity exceeds first-line management",
          "The tumour is small and straightforward to manage on yard",
          "Referral is unrelated to prognosis or complexity",
          "Referral is needed only if the owner requests euthanasia immediately",
        ],
        0,
        "Correct. Referral is appropriate when complexity, prognosis, or site warrants it."
      ),
    ];
  }

  if (lower.includes("stillbirths") || lower.includes("bacterial septicaemia and meningitis") || lower.includes("polyarthritis and omphalophlebitis")) {
    return [
      quiz(
        "Which condition is a recognised neonatal calf problem covered in this seminar?",
        ["Bacterial septicaemia", "Cranial cruciate rupture", "Equine sinusitis", "Pseudocyesis"],
        0,
        "Correct. Bacterial septicaemia is a recognised neonatal calf problem."
      ),
      quiz(
        "Why is omphalophlebitis important in bovine neonates?",
        [
          "Umbilical infection can act as a route for systemic disease",
          "It affects only horn growth",
          "It is always incidental and harmless",
          "It occurs only after weaning",
        ],
        0,
        "Correct. Umbilical infection can have major systemic consequences."
      ),
    ];
  }

  if (lower.includes("thyroid neoplasia")) {
    return [
      quiz(
        "How do thyroid tumours differ commonly between dogs and cats clinically?",
        [
          "Cats more often have functional hyperthyroid-associated disease, whereas dogs more often have malignant thyroid carcinoma",
          "Dogs and cats show identical tumour biology and presentation",
          "Cats never develop thyroid neoplasia",
          "Dogs only develop benign functional thyroid adenomas",
        ],
        0,
        "Correct. Important clinical differences exist between canine and feline thyroid neoplasia."
      ),
      quiz(
        "Why does species matter in thyroid neoplasia?",
        [
          "Species differences affect presentation, tumour behaviour, and management",
          "Species does not alter prognosis or work-up",
          "Only histology matters, not species",
          "Species differences are relevant only after surgery",
        ],
        0,
        "Correct. Species influences presentation and management."
      ),
    ];
  }

  if (lower.includes("perinatal mortality")) {
    return [
      quiz(
        "Which disorder can contribute to perinatal mortality in sheep through effects on the ewe and neonate?",
        ["Metabolic disease or mastitis", "Otitis externa", "Mitral valve disease", "Thoracic trauma"],
        0,
        "Correct. Metabolic disorders and mastitis can contribute to perinatal losses."
      ),
      quiz(
        "What is the main goal of treatment and control planning for these conditions?",
        [
          "Reduce ewe disease and improve survival of lambs around parturition",
          "Increase breeding-season length only",
          "Avoid examination of the udder and metabolic status",
          "Treat every ewe identically without diagnosis",
        ],
        0,
        "Correct. The aim is to reduce maternal disease and improve neonatal outcomes."
      ),
    ];
  }

  if (lower.includes("advise clients on a variety of common scenarios")) {
    return [
      quiz(
        "When advising a client in a bovine udder health case, what should the advice be based on?",
        [
          "Integration of clinical findings, likely mastitis pattern, and practical herd context",
          "Only the client’s preferred antibiotic choice",
          "Ignoring culture or management information",
          "A standard answer unrelated to the scenario",
        ],
        0,
        "Correct. Good advice integrates the case details with herd context."
      ),
      quiz(
        "Why is scenario-based mastitis advice different between farms?",
        [
          "Management, pathogen patterns, and herd circumstances differ between farms",
          "All mastitis scenarios require identical advice",
          "Farm context is irrelevant to udder-health planning",
          "Only milk yield matters in mastitis control",
        ],
        0,
        "Correct. Different herd contexts require tailored advice."
      ),
    ];
  }

  if (lower.includes("urinary tract disorders") && lower.includes("equids")) {
    return [
      quiz(
        "Which presentation is included within the equine urinary tract disorders covered by this ILO?",
        ["Pigmenturia", "Patent ductus arteriosus", "Sarcoid", "Mastitis"],
        0,
        "Correct. Pigmenturia is one of the urinary presentations listed."
      ),
      quiz(
        "Why must prognosis and management differ between obstructive disease and uncomplicated infection in equine urinary cases?",
        [
          "The underlying pathology and urgency are different",
          "All urinary disorders in equids behave identically",
          "Obstructive disease is never urgent",
          "Infection and obstruction require the same treatment plan in every case",
        ],
        0,
        "Correct. Different urinary disorders have different urgency and management needs."
      ),
    ];
  }

  if (lower.includes("mechanisms, and be able to give relevant examples of conditions, that can cause concentric and eccentric ventricular hypertrophy")) {
    return [
      quiz(
        "Which type of load classically causes concentric ventricular hypertrophy?",
        ["Pressure overload", "Volume overload", "Acute dehydration", "Pleural effusion"],
        0,
        "Correct. Pressure overload classically drives concentric hypertrophy."
      ),
      quiz(
        "Which type of load classically causes eccentric ventricular hypertrophy?",
        ["Volume overload", "Pressure overload", "Acute airway obstruction", "Pericardial tamponade alone"],
        0,
        "Correct. Volume overload classically drives eccentric hypertrophy."
      ),
    ];
  }

  if (lower.includes("valvular endocardiosis and endocarditis")) {
    return [
      quiz(
        "Which lesion is characterised by degenerative change of the valve rather than infection?",
        ["Valvular endocardiosis", "Valvular endocarditis", "Myocarditis", "Pericarditis"],
        0,
        "Correct. Endocardiosis is degenerative; endocarditis is infectious/inflammatory."
      ),
      quiz(
        "What is a major functional consequence of significant valvular disease?",
        [
          "Regurgitation with secondary cardiac remodelling and heart failure risk",
          "Loss of all coronary blood flow immediately",
          "Primary skeletal muscle weakness",
          "Direct renal obstruction",
        ],
        0,
        "Correct. Important valvular lesions can lead to regurgitation and secondary cardiac changes."
      ),
    ];
  }

  if (lower.includes("neoplastic diseases that may occur in the lungs")) {
    return [
      quiz(
        "A primary neoplasm arising from respiratory epithelium in the lung is most likely to be a:",
        ["Carcinoma", "Sarcoma of cartilage only", "Myopathy", "Lymph node hyperplasia"],
        0,
        "Correct. Primary epithelial lung neoplasms are typically carcinomas."
      ),
      quiz(
        "Why are species differences relevant when considering pulmonary neoplasia?",
        [
          "Different tumour types and frequencies vary between species",
          "Pulmonary neoplasia is identical across all species",
          "Species matters only after histology is complete",
          "Only humans develop clinically important lung tumours",
        ],
        0,
        "Correct. Species differences can influence tumour prevalence and type."
      ),
    ];
  }

  if (lower.includes("indications for diagnostic tests in the cardiac patient")) {
    return [
      quiz(
        "Why are diagnostic tests indicated in a cardiac patient?",
        [
          "To define the lesion, assess severity, and guide management",
          "To replace auscultation and examination completely",
          "To avoid creating a differential list",
          "To confirm every murmur has the same cause",
        ],
        0,
        "Correct. Cardiac diagnostics are used to define disease and guide management."
      ),
      quiz(
        "Which test is especially useful for structural assessment of the heart?",
        ["Echocardiography", "Urine dipstick", "Otoscopy", "Orthopaedic radiography"],
        0,
        "Correct. Echocardiography is central to structural cardiac assessment."
      ),
    ];
  }

  if (lower.includes("ecg deflections") || lower.includes("supraventricular and ventricular tachyarrhythmias")) {
    return [
      quiz(
        "Which ECG deflection represents ventricular depolarisation?",
        ["QRS complex", "P wave", "T wave", "PR interval"],
        0,
        "Correct. The QRS complex represents ventricular depolarisation."
      ),
      quiz(
        "What feature helps distinguish a ventricular tachyarrhythmia from a supraventricular one on ECG?",
        [
          "A broad abnormal QRS complex is more suggestive of ventricular origin",
          "A normal narrow QRS always proves ventricular origin",
          "The presence of any P wave rules out supraventricular rhythm",
          "Tachyarrhythmias cannot be differentiated on ECG",
        ],
        0,
        "Correct. QRS morphology is an important clue to arrhythmia origin."
      ),
    ];
  }

  if (lower.includes("nasal foreign bodies") || lower.includes("chronic rhinitis") || lower.includes("common nasal tumours")) {
    return [
      quiz(
        "Which condition is a differential for chronic nasal discharge in dogs and cats?",
        ["Chronic rhinitis", "Dilated cardiomyopathy", "Pyometra", "Intervertebral disc disease"],
        0,
        "Correct. Chronic rhinitis is an important nasal differential."
      ),
      quiz(
        "What is a key management principle for a nasal foreign body?",
        [
          "Remove the foreign material and address secondary inflammation or infection if present",
          "Use antitussives alone and avoid examination",
          "Treat all cases as nasal neoplasia",
          "Delay intervention until the discharge resolves spontaneously",
        ],
        0,
        "Correct. Foreign bodies usually require removal and appropriate follow-up management."
      ),
    ];
  }

  if (lower.includes("pathophysiologic processes that lead to a cough")) {
    return [
      quiz(
        "What is the purpose of a cough reflex?",
        [
          "To help clear material or irritation from the airways",
          "To improve ventricular contractility",
          "To regulate urine concentration",
          "To initiate swallowing",
        ],
        0,
        "Correct. Coughing is a protective airway reflex."
      ),
      quiz(
        "Which process can trigger coughing?",
        [
          "Airway irritation, inflammation, or mechanical stimulation",
          "Normal gastric emptying only",
          "Stable arterial blood pressure alone",
          "An intact patellar reflex",
        ],
        0,
        "Correct. Cough is triggered by airway irritation or mechanical stimulation."
      ),
    ];
  }

  if (lower.includes("dental conditions") && lower.includes("dentigerous cysts")) {
    return [
      quiz(
        "Which lesion can develop around an unerupted tooth?",
        ["A dentigerous cyst", "A patent ductus arteriosus", "A pleural effusion", "A meniscal tear"],
        0,
        "Correct. Unerupted teeth can be associated with dentigerous cysts."
      ),
      quiz(
        "Why is decision-making important across these small-animal dental conditions?",
        [
          "Different lesions have different pathology, prognosis, and treatment options",
          "All dental lesions are managed by extraction alone",
          "Pathology is irrelevant once pain is present",
          "Referral is never appropriate in dental disease",
        ],
        0,
        "Correct. Dental conditions differ substantially in pathology and management."
      ),
    ];
  }

  if (lower.includes("lymphatics and a lymph node")) {
    return [
      quiz(
        "What is a major function of a lymph node?",
        [
          "Filter lymph and support immune surveillance",
          "Produce bile",
          "Act as a synovial joint cushion",
          "Generate ECG deflections",
        ],
        0,
        "Correct. Lymph nodes filter lymph and are important in immunity."
      ),
      quiz(
        "Why is knowledge of the lymphatic system relevant to oncology?",
        [
          "Because lymphatic drainage influences tumour spread and nodal metastasis",
          "Because lymphatics are unrelated to cancer biology",
          "Because only blood vessels are relevant in metastasis",
          "Because lymph nodes are never sampled in oncology",
        ],
        0,
        "Correct. The lymphatic system is highly relevant to tumour spread."
      ),
    ];
  }

  if (lower.includes("thoracocentesis")) {
    return [
      quiz(
        "What is thoracocentesis used for in a respiratory emergency?",
        [
          "Removal of air or fluid from the pleural space",
          "Flushing the nasal cavity",
          "Sampling urine from the bladder",
          "Administering an epidural",
        ],
        0,
        "Correct. Thoracocentesis removes pleural air or fluid."
      ),
      quiz(
        "Which condition is a classic indication for urgent thoracocentesis?",
        ["Tension pneumothorax", "Uncomplicated diarrhoea", "Otitis externa", "Cruciate rupture"],
        0,
        "Correct. Tension pneumothorax is a classic urgent indication."
      ),
    ];
  }

  if (lower.includes("strict aseptic technique is important when performing surgery")) {
    return [
      quiz(
        "What is the main consequence of poor aseptic technique during surgery?",
        [
          "Increased contamination and higher surgical site infection risk",
          "Improved tissue healing speed",
          "Loss of the need for wound care",
          "Guaranteed shorter anaesthetic time",
        ],
        0,
        "Correct. Poor aseptic technique increases contamination and infection risk."
      ),
      quiz(
        "Which measure helps achieve aseptic technique during surgery?",
        [
          "Appropriate patient preparation and sterile instrument handling",
          "Touching sterile instruments after handling non-sterile surfaces",
          "Skipping clipping and skin preparation",
          "Using antibiotics instead of sterile technique",
        ],
        0,
        "Correct. Asepsis depends on correct preparation and sterile handling."
      ),
    ];
  }

  if (lower.includes("amoxicillin") && lower.includes("clavulanic acid")) {
    return [
      quiz(
        "What is the role of clavulanic acid in the amoxicillin-clavulanate combination?",
        [
          "It inhibits some beta-lactamases and protects amoxicillin activity",
          "It converts amoxicillin into a sedative",
          "It blocks folate synthesis directly",
          "It acts only as a flavouring excipient",
        ],
        0,
        "Correct. Clavulanic acid helps protect amoxicillin from some beta-lactamases."
      ),
      quiz(
        "Why is this combination useful clinically?",
        [
          "It can extend useful activity against beta-lactamase-producing bacteria",
          "It removes the need for bacterial diagnosis",
          "It makes all infections bacteriostatic",
          "It avoids the need for dosing intervals",
        ],
        0,
        "Correct. The combination may improve activity where beta-lactamase is relevant."
      ),
    ];
  }

  if (lower.includes("foot trimming crush")) {
    return [
      quiz(
        "What is the purpose of a foot trimming crush in bovine claw work?",
        [
          "Safe restraint of the cow during examination and treatment",
          "Measurement of milk yield",
          "Replacement of analgesia in painful cases",
          "Pregnancy diagnosis during trimming",
        ],
        0,
        "Correct. A trimming crush provides safer restraint for bovine foot work."
      ),
      quiz(
        "Why might analgesia be an additional aid to restraint during painful claw procedures?",
        [
          "It reduces pain-driven reactions and improves safety and welfare",
          "It replaces the need for any physical restraint",
          "It is used only after the procedure ends",
          "It prevents hoof horn growth",
        ],
        0,
        "Correct. Analgesia improves welfare and can reduce dangerous reactions."
      ),
    ];
  }

  if (lower.includes("risks associated with anaesthesia in exotic species")) {
    return [
      quiz(
        "Which factor contributes to the higher anaesthetic risk often seen in exotic species?",
        [
          "Species-specific physiological and airway challenges",
          "Guaranteed ease of monitoring in all exotic patients",
          "Uniform drug responses across all taxa",
          "Absence of thermal instability",
        ],
        0,
        "Correct. Exotic patients often present species-specific physiological and airway challenges."
      ),
      quiz(
        "Which peri-anaesthetic issue is especially important in many exotic patients?",
        [
          "Thermal support and close physiological monitoring",
          "Avoiding all airway planning",
          "Using the dog protocol unchanged",
          "Skipping recovery planning",
        ],
        0,
        "Correct. Thermal instability and monitoring are especially important in many exotic patients."
      ),
    ];
  }

  if (lower.includes("poultry transport is a welfare concern")) {
    return [
      quiz(
        "Which transport factor is especially important for poultry welfare?",
        [
          "Temperature and ventilation during transport",
          "The paint colour of the vehicle",
          "Whether the route uses a motorway",
          "The breed name written on the paperwork",
        ],
        0,
        "Correct. Thermal environment and ventilation are major welfare determinants."
      ),
      quiz(
        "Which welfare problem can develop during poultry transport?",
        [
          "Thermal stress and handling-related injury",
          "Immediate ruminal acidosis",
          "Cruciate ligament rupture",
          "Dentigerous cyst formation",
        ],
        0,
        "Correct. Poultry transport can expose birds to thermal and handling stress."
      ),
    ];
  }

  if (lower.includes("medicine record keeping")) {
    return [
      quiz(
        "What is a key reason medicine records are required in production animal practice?",
        [
          "Traceability and legal compliance",
          "They replace withdrawal periods",
          "They are optional if treatment works",
          "They are needed only for controlled drugs",
        ],
        0,
        "Correct. Medicine records support traceability and legal compliance."
      ),
      quiz(
        "Why should adverse reactions be reported?",
        [
          "To support pharmacovigilance and medicine safety monitoring",
          "To replace the clinical record",
          "Only if the drug was ineffective",
          "Only for human medicines",
        ],
        0,
        "Correct. Reporting adverse reactions supports pharmacovigilance."
      ),
    ];
  }

  if (lower.includes("under care")) {
    return [
      quiz(
        "What does the RCVS 'Under Care' concept support in practice?",
        [
          "A vet’s professional basis for taking responsibility and prescribing",
          "Automatic prescribing without knowledge of the patient",
          "Removal of the need for clinical assessment",
          "A rule that applies only to imaging referrals",
        ],
        0,
        "Correct. 'Under Care' underpins professional responsibility and prescribing."
      ),
      quiz(
        "Which statement best fits a patient being appropriately 'Under Care'?",
        [
          "The vet has sufficient knowledge of the animal or group to take responsibility",
          "Any previous contact with the practice is always enough",
          "Owner preference alone determines it",
          "It is unrelated to prescribing decisions",
        ],
        0,
        "Correct. Being 'Under Care' means the vet has sufficient relevant knowledge to take responsibility."
      ),
    ];
  }

  if (lower.includes("identify reputable sources of information on veterinary poisonings")) {
    return [
      quiz(
        "Which source is most appropriate for checking toxic dose information in a poisoning case?",
        [
          "A reputable veterinary toxicology reference source",
          "An unverified anecdotal forum",
          "A general pet blog with no references",
          "The first social media reply available",
        ],
        0,
        "Correct. Toxicology decisions should use reputable veterinary sources."
      ),
      quiz(
        "What is the main benefit of using a reputable toxicology source?",
        [
          "Accurate species-relevant risk assessment and management guidance",
          "It removes the need to know the toxin involved",
          "It proves every poisoning diagnosis immediately",
          "It replaces clinical examination",
        ],
        0,
        "Correct. Good sources support accurate, species-appropriate management."
      ),
    ];
  }

  if (lower.includes("bovine respiratory disease") && lower.includes("investigation")) {
    return [
      quiz(
        "Why is data interpretation important in a BRD investigation?",
        [
          "It helps identify likely drivers of disease and appropriate control measures",
          "It replaces examination of affected calves",
          "It proves all respiratory disease is infectious",
          "It is useful only after the outbreak has ended",
        ],
        0,
        "Correct. Interpreting investigation data guides control strategy."
      ),
      quiz(
        "Which type of information is especially useful in a BRD investigation?",
        [
          "Clinical patterns together with management, environment, and treatment records",
          "Only the farm postcode",
          "Only one rectal temperature from one calf",
          "Only whether the calves are male or female",
        ],
        0,
        "Correct. BRD investigation depends on integrating case and management data."
      ),
    ];
  }

  if (lower.includes("respiratory medicine and respiratory surgery lectures to case presentations")) {
    return [
      quiz(
        "When applying respiratory lecture knowledge to a case presentation, what is the key first step?",
        [
          "Match the presenting problem to a structured differential list and stabilisation priority",
          "Choose surgery before imaging or localisation",
          "Ignore whether the patient is upper or lower airway",
          "Treat every case as infectious first",
        ],
        0,
        "Correct. Good case reasoning starts with problem localisation and prioritised differentials."
      ),
      quiz(
        "Why is it useful to integrate medical and surgical respiratory teaching in case work?",
        [
          "Some cases need medical stabilisation, some surgery, and some both",
          "All respiratory disease is either purely medical or purely surgical",
          "Respiratory surgery never depends on medical diagnosis",
          "Case presentations do not require differential diagnosis",
        ],
        0,
        "Correct. Respiratory cases often require integrated medical-surgical reasoning."
      ),
    ];
  }

  if (lower.includes("sudden collapse in dogs and cats")) {
    return [
      quiz(
        "What is a major pathophysiological category that can lead to sudden collapse in dogs and cats?",
        ["Failure of perfusion to the brain", "Simple lameness only", "Normal sleep", "Mild pruritus"],
        0,
        "Correct. Collapse commonly results from failure of cerebral perfusion or related homeostatic failure."
      ),
      quiz(
        "Why is understanding physiology and homeostasis important in collapse cases?",
        [
          "Because different disruptions can produce similar collapse presentations",
          "Because collapse is always caused by the same disease process",
          "Because anatomy is irrelevant in collapse",
          "Because collapse cases never need prioritised differentials",
        ],
        0,
        "Correct. Similar collapse can result from different underlying physiological failures."
      ),
    ];
  }

  if (lower.includes("ovine pasteurellosis")) {
    return [
      quiz(
        "What type of disease is ovine pasteurellosis?",
        ["A bacterial respiratory disease of sheep", "A parasitic skin disease", "A cardiac conduction disorder", "A reproductive hormonal disease"],
        0,
        "Correct. Ovine pasteurellosis is an important bacterial respiratory disease."
      ),
      quiz(
        "Which measure is relevant to prevention of ovine pasteurellosis?",
        [
          "Appropriate management and vaccination where indicated",
          "Routine thoracocentesis of the flock",
          "Avoiding all respiratory examinations",
          "Treating only once deaths begin",
        ],
        0,
        "Correct. Prevention relies on management and, where appropriate, vaccination."
      ),
    ];
  }

  if (lower.includes("infectious disease outbreak") && lower.includes("nasal discharge")) {
    return [
      quiz(
        "What is the first management priority in an equine infectious respiratory disease outbreak?",
        [
          "Implement biosecurity and isolate affected or suspect individuals",
          "Move all horses between yards to spread exposure evenly",
          "Ignore differential diagnosis until the outbreak ends",
          "Treat every horse with the same antibiotic immediately",
        ],
        0,
        "Correct. Biosecurity and isolation are early priorities in outbreak management."
      ),
      quiz(
        "Why is a structured differential framework useful for equine nasal discharge during an outbreak?",
        [
          "Because not all nasal discharge is due to the same infectious cause",
          "Because nasal discharge always proves strangles",
          "Because outbreak management does not require differential diagnosis",
          "Because nasal discharge has no relevance to yard-level decisions",
        ],
        0,
        "Correct. A structured framework helps separate infectious from non-infectious causes."
      ),
    ];
  }

  if (lower.includes("suspected cardiac disease presenting as an emergency") || lower.includes("stabilising a patient presenting as a cardiac emergency")) {
    return [
      quiz(
        "What is the first priority in a cardiac emergency presentation?",
        [
          "Stabilise oxygenation, perfusion, and major immediate threats",
          "Complete a full elective cardiology work-up before intervention",
          "Delay all treatment until echocardiography is done",
          "Assume every emergency murmur is benign",
        ],
        0,
        "Correct. Emergency cardiac care starts with stabilisation."
      ),
      quiz(
        "Why does emergency presentation change the approach to a cardiac patient?",
        [
          "Immediate stabilisation priorities may come before full diagnostic characterisation",
          "Emergency cases are managed the same as routine outpatient murmurs",
          "Diagnostics are unnecessary in emergency cardiac disease",
          "Stabilisation is relevant only after treatment fails",
        ],
        0,
        "Correct. Emergency cardiac care prioritises stabilisation first."
      ),
    ];
  }

  if (lower.includes("indcations for diagnostic tests in the cardiac patient") || lower.includes("indications for diagnostic tests in the cardiac patient")) {
    return [
      quiz(
        "What is the purpose of diagnostic tests in a cardiac patient?",
        [
          "To define the lesion, assess severity, and guide management",
          "To replace auscultation and examination completely",
          "To avoid creating a differential list",
          "To confirm every murmur has the same cause",
        ],
        0,
        "Correct. Cardiac diagnostics are used to define disease and guide management."
      ),
      quiz(
        "Which test is especially useful for structural assessment of the heart?",
        ["Echocardiography", "Urine dipstick", "Otoscopy", "Orthopaedic radiography"],
        0,
        "Correct. Echocardiography is central to structural cardiac assessment."
      ),
    ];
  }

  if (lower.includes("appropriate management of patients presenting with common respiratory emergencies")) {
    return [
      quiz(
        "What is the first priority when managing a patient with a respiratory emergency?",
        [
          "Stabilise the patient and minimise respiratory stress",
          "Perform exhaustive diagnostics before oxygen support",
          "Delay intervention until imaging is complete",
          "Assume every case is cardiac until proven otherwise",
        ],
        0,
        "Correct. Respiratory emergencies require prompt stabilisation."
      ),
      quiz(
        "Why does management need to be adapted to the specific respiratory emergency?",
        [
          "Different causes of respiratory distress need different immediate interventions",
          "All respiratory emergencies are treated identically",
          "Emergency management matters only after diagnosis is complete",
          "Respiratory emergencies never require oxygen support",
        ],
        0,
        "Correct. Immediate priorities differ between causes of respiratory distress."
      ),
    ];
  }

  if (lower.includes("data derived from a detailed bovine respiratory disease (brd) investigation")) {
    return [
      quiz(
        "What is the value of interpreting data from a BRD investigation?",
        [
          "It helps identify likely drivers of disease and appropriate control measures",
          "It replaces examination of affected calves",
          "It proves all respiratory disease is infectious",
          "It is useful only after the outbreak has ended",
        ],
        0,
        "Correct. Interpreting investigation data guides control strategy."
      ),
      quiz(
        "Which information is especially useful in a BRD investigation?",
        [
          "Clinical patterns together with management, environment, and treatment records",
          "Only the farm postcode",
          "Only one rectal temperature from one calf",
          "Only whether the calves are male or female",
        ],
        0,
        "Correct. BRD investigation depends on integrating case and management data."
      ),
    ];
  }

  return null;
}

const data = JSON.parse(fs.readFileSync(dataPath, "utf8"));
let updated = 0;
for (const item of data.items) {
  const replacement = makeReplacement(item);
  if (!replacement) continue;
  if (JSON.stringify(item.quiz) !== JSON.stringify(replacement)) {
    item.quiz = replacement;
    updated += 1;
  }
}

fs.writeFileSync(dataPath, JSON.stringify(data, null, 2) + "\n", "utf8");
fs.writeFileSync(jsPath, "window.ILOS_DATA = " + JSON.stringify(data, null, 2) + ";\n", "utf8");
console.log("UPDATED", updated);
