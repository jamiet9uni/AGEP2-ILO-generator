param(
    [string]$DocPath = "D:\Dnd\ILOs\ILOs agep 2.docx",
    [string]$SupplementPath = (Join-Path $PSScriptRoot "manual-ilos.txt"),
    [string]$QuizBankPath = (Join-Path $PSScriptRoot "ilo-quiz-bank.json"),
    [string]$JsonOutputPath = (Join-Path $PSScriptRoot "ilos-data.json"),
    [string]$JsOutputPath = (Join-Path $PSScriptRoot "ilos-data.js")
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Get-WordDocumentLines {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    try {
        $openLines = $null
        try {
            $activeWord = [Runtime.InteropServices.Marshal]::GetActiveObject("Word.Application")
            if ($activeWord -and $activeWord.Documents.Count -gt 0) {
                for ($docIndex = 1; $docIndex -le $activeWord.Documents.Count; $docIndex++) {
                    $candidate = $activeWord.Documents.Item($docIndex)
                    if ($candidate.FullName -eq $Path) {
                        $openLines = New-Object System.Collections.Generic.List[string]
                        for ($i = 1; $i -le $candidate.Paragraphs.Count; $i++) {
                            $text = [string]$candidate.Paragraphs.Item($i).Range.Text
                            $text = $text -replace "[`r`a]", ""
                            $text = $text -replace [char]0xA0, " "
                            $text = $text.Trim()
                            if ($text) {
                                $openLines.Add($text)
                            }
                        }

                        break
                    }
                }
            }
        } catch {
            # Fall back to reading the saved .docx package below.
        }

        Add-Type -AssemblyName System.IO.Compression
        Add-Type -AssemblyName System.IO.Compression.FileSystem

        $lines = New-Object System.Collections.Generic.List[string]

        $fileStream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
        $zip = New-Object System.IO.Compression.ZipArchive($fileStream, [System.IO.Compression.ZipArchiveMode]::Read, $false)
        try {
            $entry = $zip.GetEntry("word/document.xml")
            if (-not $entry) {
                throw "word/document.xml was not found in '$Path'."
            }

            $stream = $entry.Open()
            try {
                $reader = New-Object System.IO.StreamReader($stream)
                $xmlContent = $reader.ReadToEnd()
            } finally {
                if ($reader) { $reader.Dispose() }
                $stream.Dispose()
            }

            $xml = New-Object System.Xml.XmlDocument
            $xml.PreserveWhitespace = $true
            $xml.LoadXml($xmlContent)

            $ns = New-Object System.Xml.XmlNamespaceManager($xml.NameTable)
            $ns.AddNamespace("w", "http://schemas.openxmlformats.org/wordprocessingml/2006/main")

            foreach ($paragraph in $xml.SelectNodes("//w:body//w:p", $ns)) {
                $textParts = New-Object System.Collections.Generic.List[string]
                foreach ($runNode in $paragraph.SelectNodes(".//w:t | .//w:tab | .//w:br", $ns)) {
                    switch ($runNode.LocalName) {
                        "t" { $textParts.Add([string]$runNode.InnerText) }
                        "tab" { $textParts.Add(" ") }
                        "br" { $textParts.Add(" ") }
                    }
                }

                $text = (($textParts -join "") -replace [char]0xA0, " ").Trim()
                if ($text) {
                    $lines.Add($text)
                }
            }
        } finally {
            $zip.Dispose()
            $fileStream.Dispose()
        }

        if ($openLines -and $openLines.Count -gt $lines.Count) {
            return $openLines
        }

        return $lines
    } catch {
        throw "Failed to read Word document '$Path': $($_.Exception.Message)"
    }
}

function Get-TextLines {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $lines = New-Object System.Collections.Generic.List[string]
    foreach ($line in [System.IO.File]::ReadAllLines($Path)) {
        $text = ($line -replace [char]0xA0, " ").Trim()
        if ($text) {
            $lines.Add($text)
        }
    }
    return $lines
}

function Normalize-ContentType {
    param([string]$ContentType)

    $rawValue = if ($null -eq $ContentType) { "" } else { $ContentType }
    $value = ($rawValue -replace "\s+", " ").Trim().ToLowerInvariant()
    switch ($value) {
        "lecture" { return "Lecture" }
        "practical" { return "Practical" }
        "cbl" { return "CBL" }
        "ccbl" { return "CCBL" }
        "coursework" { return "Coursework" }
        "seminar" { return "Seminar" }
        "flipped classroom" { return "Flipped Classroom" }
        default {
            if (-not $value) { return "Unknown" }
            return "Unknown"
        }
    }
}

function Test-IsKnownContentType {
    param([string]$Text)

    return (Normalize-ContentType $Text) -ne "Unknown"
}

function Test-IsUrlLine {
    param([string]$Text)

    $rawValue = if ($null -eq $Text) { "" } else { $Text.Trim() }
    return $rawValue -match "^https?://"
}

function Get-SessionFallbackTitle {
    param(
        [string]$Week,
        [string]$ContentType,
        [string]$Link,
        [string]$AlternateLink
    )

    if ($ContentType -eq "CCBL") {
        return "Clinical Reasoning Case"
    }
    if ($ContentType -eq "CBL") {
        return "Case-Based Learning Case"
    }
    if ($ContentType -eq "Coursework") {
        return "Coursework Session"
    }
    if ($ContentType -eq "Practical") {
        return "Practical Session"
    }
    if ($ContentType -eq "Flipped Classroom") {
        return "Flipped Classroom Session"
    }
    if ($ContentType -eq "Seminar") {
        return "Seminar Session"
    }
    if ($ContentType -eq "Lecture") {
        return "Lecture Session"
    }
    return "$ContentType Session"
}

function Resolve-SessionTitle {
    param(
        [string]$Week,
        [string]$ContentType,
        [string]$Title,
        [string]$Link
    )

    $cleanTitle = if ($null -eq $Title) { "" } else { $Title.Trim() }
    $cleanLink = if ($null -eq $Link) { "" } else { $Link.Trim() }
    $overrides = @{
        "_10046006_1" = "Clinical Reasoning Case"
        "_10098862_1" = "Clinical Reasoning Case"
        "_10104270_1" = "Clinical Reasoning Case"
        "_10105820_1" = "Clinical Reasoning Case"
        "_10127789_1" = "Clinical Reasoning Case"
        "_10150112_1" = "Clinical Reasoning Case"
        "_10178859_1" = "Clinical Reasoning Case"
        "_9707496_1"  = "Pain Concepts and Analgesia Principles"
        "_9850830_1"  = "Veterinary Medicine and Disease Surveillance 1"
        "_9850937_1"  = "Veterinary Medicine and Disease Surveillance 2"
        "_9837220_1"  = "Functional Divisions of the Nervous System"
        "_10138405_1" = "Veterinary Surgery, Legislation and Professional Conduct"
    }

    foreach ($key in $overrides.Keys) {
        if ($cleanLink -like "*$key*") {
            return $overrides[$key]
        }
    }

    return $cleanTitle
}

function Get-BlockFromWeek {
    param([string]$Week)

    $rawValue = if ($null -eq $Week) { "" } else { $Week }
    if ($rawValue -match "Week\s*P1" -or $rawValue -match "^P1$") {
        return "Reproduction, Endocrine and Urinary Teaching Block"
    }
    $match = [regex]::Match($rawValue, "Week\s+(\d+)", [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
    if (-not $match.Success) {
        return "Cardiorespiratory and Dentistry Teaching Block"
    }

    $weekNumber = [int]$match.Groups[1].Value
    if ($weekNumber -ge 0 -and $weekNumber -le 4) {
        return "Musculoskeletal Teaching Block"
    }
    if ($weekNumber -ge 5 -and $weekNumber -le 9) {
        return "Neurological Teaching Block"
    }
    if ($weekNumber -ge 10 -and $weekNumber -le 12) {
        return "Veterinary Public Health and Disease Teaching Block"
    }
    if ($weekNumber -ge 13 -and $weekNumber -le 18) {
        return "Reproduction, Endocrine and Urinary Teaching Block"
    }
    return "Cardiorespiratory and Dentistry Teaching Block"
}

function Clean-IloText {
    param([string]$Text)

    $rawValue = if ($null -eq $Text) { "" } else { $Text }
    $value = ($rawValue -replace "^[^\p{L}\p{N}]+\s*", "")
    $value = $value -replace "^\d+\s*[-.)]\s*", ""
    $value = $value -replace "^[A-Za-z]\)\s*", ""
    $value = $value -replace "^[A-Za-z]\.\s*", ""
    $value = $value -replace "^\(\w+\)\s*", ""
    $value = $value -replace "\s+", " "
    return $value.Trim()
}

function Test-IsIloLine {
    param([string]$Text)

    $value = Clean-IloText $Text
    if (-not $value) {
        return $false
    }

    $verbs = @(
        "Apply", "Appreciate", "Briefly describe", "Briefly explain", "Briefly state",
        "Be able to list", "Choose", "Compare", "Compare and contrast", "Complete", "Create",
        "Define", "Demonstrate", "Describe", "Discuss", "Explain", "Identify", "List",
        "Manipulate", "Name", "On a", "Outline", "Palpate", "Place", "Provide",
        "Recognise", "Select", "State", "Summarise", "Use", "With reference to"
    )

    foreach ($verb in $verbs) {
        if ($value.StartsWith($verb, [System.StringComparison]::OrdinalIgnoreCase)) {
            return $true
        }
    }

    return $false
}

function Test-IsSubpointLine {
    param([string]$Text)

    $rawValue = if ($null -eq $Text) { "" } else { $Text.Trim() }
    return ($rawValue -match "^[A-Za-z][\).]\s+")
}

function New-Mcq {
    param(
        [string]$Prompt,
        [string[]]$Options,
        [int]$CorrectIndex,
        [string]$CorrectFeedback
    )

    return [pscustomobject]@{
        prompt = $Prompt
        options = @($Options)
        correctIndex = $CorrectIndex
        correctFeedback = $CorrectFeedback
    }
}

function Get-QuizSet {
    param(
        [string]$Ilo,
        [string]$Title,
        [string]$ContentType
    )

    $clean = (Clean-IloText $Ilo).TrimEnd(".")
    $topic = "$Title $clean"
    $quiz = New-Object System.Collections.Generic.List[object]

    switch -Regex ($topic) {
        "Practical Sedation and Premedication of Small Animals Part A|Practical Sedation and Premedication of Small Animals Part B|premedication|sedation protocol|premedicated patient|sedated patient" {
            $quiz.Add((New-Mcq "A key aim of premedication is to:" @("Reduce stress and improve peri-anaesthetic management", "Replace all monitoring", "Eliminate the need for induction agents in every case", "Guarantee recovery without supervision") 0 "Correct. Premedication is used to reduce stress and support smoother anaesthetic management."))
            $quiz.Add((New-Mcq "When selecting a sedation or premedication protocol, the best approach is to choose one based on the:" @("Patient, procedure, and clinical context", "Colour of the syringe only", "Cheapest drug available", "Same protocol for every species") 0 "Correct. Protocol choice should be tailored to the patient, procedure, and circumstances."))
            break
        }
        "How do you induce and maintain General Anaesthesia|airway|endotracheal intubation|restraint and patient positioning" {
            $quiz.Add((New-Mcq "Why is airway management central during induction and maintenance of anaesthesia?" @("A patent airway is needed for oxygen delivery and safe ventilation", "It is only relevant in horses", "It replaces monitoring of anaesthetic depth", "It is unrelated to patient positioning") 0 "Correct. Safe anaesthesia depends on maintaining a patent airway for oxygenation and ventilation."))
            $quiz.Add((New-Mcq "Correct restraint and positioning during induction are important mainly because they help:" @("Protect the patient and allow safe airway control and drug administration", "Prevent the need for anaesthetic drugs", "Eliminate all monitoring", "Avoid species differences in practice") 0 "Correct. Proper restraint and positioning protect the patient and make induction safer and more controlled."))
            break
        }
        "superficial digital flexor tendon|deep digital flexor tendon|suspensory ligament|check ligament|manica flexorum|sesamoidean ligaments|collagenous matrix of a tendon|healing in a tendon|junction between scar and healthy tissue|elastic nature of a tendon" {
            $quiz.Add((New-Mcq "Why is the collagen organisation of a tendon clinically important?" @("It determines how efficiently the tendon handles tensile load", "It mainly controls blood glucose concentration", "It replaces the role of the suspensory ligament", "It has no effect on reinjury risk") 0 "Correct. Tendon collagen alignment is central to tensile strength and function."))
            $quiz.Add((New-Mcq "Why is the junction between scar tissue and normal tendon a common weak point after injury?" @("Scar tissue is mechanically inferior and transitions poorly to normal aligned tendon", "The region is always more elastic than normal tendon", "It is protected completely by the tendon sheath", "It is unaffected by loading during exercise") 0 "Correct. The scar-normal tendon interface is a recognised weak point because the repaired tissue is biomechanically inferior."))
            break
        }
        "arteries and veins of the equine distal limb|routes of the arteries and veins|vascular and nerve supply to the foot|key vessels and nerves of the bovine distal limb" {
            $quiz.Add((New-Mcq "Why is it clinically useful to know the course of the arteries and veins in the distal limb?" @("It helps interpret perfusion, plan procedures, and localise lesions", "It only matters in post-mortem work", "It replaces the need for palpation", "It is unrelated to regional anaesthesia") 0 "Correct. Distal limb vascular anatomy matters for examination, localisation, and procedures."))
            $quiz.Add((New-Mcq "Which vessel function is matched correctly?" @("Arteries deliver blood away from the heart under pressure", "Veins always carry oxygenated blood in the distal limb", "Arteries are only relevant in radiography", "Veins supply motor innervation") 0 "Correct. Arteries carry blood away from the heart, and knowing their course is clinically important."))
            break
        }
        "nerves supplying the equine distal limb|course and area of innervation of the nerves of the equine distal limb|nerves of the distal fore/hindlimb|sensory innervation of the hindlimb|lumbosacral plexus" {
            $quiz.Add((New-Mcq "Why is precise knowledge of distal limb nerve supply clinically important?" @("It underpins neurological localisation and regional anaesthetic techniques", "It is only useful for naming structures in exams", "It replaces the need for imaging", "It is unrelated to lameness work-up") 0 "Correct. Nerve anatomy is central to localisation and regional anaesthesia."))
            $quiz.Add((New-Mcq "A nerve block works by:" @("Desensitising the territory supplied by the targeted nerve", "Improving tendon collagen alignment", "Increasing joint lubrication", "Replacing all imaging of the limb") 0 "Correct. Regional nerve blocks desensitise the area supplied by the targeted nerve."))
            break
        }
        "palmar digital|abaxial sesamoid|4 point|deep branch of the lateral palmar nerve|perform equine distal limb nerve blocks on a cadaver" {
            $quiz.Add((New-Mcq "The main purpose of sequential distal limb nerve blocks in the horse is to:" @("Localise pain to progressively smaller anatomical regions", "Sedate the horse for transport", "Treat tendon injury directly", "Assess blood pressure only") 0 "Correct. Sequential blocks help localise the source of pain within the limb."))
            $quiz.Add((New-Mcq "When a more distal nerve block abolishes lameness, the painful structure is most likely to be:" @("Within the desensitised distal region", "In the contralateral forelimb", "Always in the shoulder", "Unrelated to the blocked nerves") 0 "Correct. Improvement after a distal block localises pain to structures within the desensitised area."))
            break
        }
        "tendon sheath|bursa|carpal sheath|tarsal sheath|digital sheath|synovial membranes of the carpus and tarsus" {
            $quiz.Add((New-Mcq "What is the main function of a tendon sheath or bursa?" @("To reduce friction between moving structures", "To increase bone density", "To provide motor innervation", "To replace ligaments") 0 "Correct. Tendon sheaths and bursae reduce friction and facilitate movement."))
            $quiz.Add((New-Mcq "Why is communication between synovial compartments clinically important?" @("Disease or injected material may spread between communicating spaces", "It has no practical relevance", "It prevents synovial infection", "It removes the need for anatomical knowledge") 0 "Correct. Communicating synovial spaces matter clinically for diagnosis, treatment, and spread of pathology."))
            break
        }
        "stay apparatus|reciprocal apparatus" {
            $quiz.Add((New-Mcq "What is the main function of the equine stay apparatus?" @("To allow prolonged standing with reduced muscular effort", "To increase speed during gallop only", "To prevent all joint flexion", "To support blood transfusion") 0 "Correct. The stay apparatus helps the horse stand with minimal active muscular effort."))
            $quiz.Add((New-Mcq "The reciprocal apparatus of the equine hindlimb links movement most closely between the:" @("Stifle and hock", "Shoulder and elbow", "Hip and fetlock only", "Carpus and coffin joint") 0 "Correct. The reciprocal apparatus couples movement of the stifle and hock."))
            break
        }
        "ultrasonographic image of the check ligament|palmar metacarpal structures on ultrasound|alternative imaging methods for further examination of the equine distal limb|computed tomography|CT compared to radiography" {
            $quiz.Add((New-Mcq "Why is probe orientation important when imaging tendons and ligaments with ultrasound?" @("Poor orientation can create artefact and mimic lesions", "It changes the blood type of the patient", "It removes the need for clipping", "It is irrelevant once gel is applied") 0 "Correct. Ultrasound artefact is strongly influenced by probe angle and orientation."))
            $quiz.Add((New-Mcq "A major reason to use cross-sectional imaging such as CT is that it:" @("Reduces superimposition and improves assessment of complex structures", "Uses no ionising radiation", "Always replaces radiography", "Can only image soft tissue") 0 "Correct. CT is useful because it reduces superimposition and improves structural detail."))
            break
        }
        "drugs licensed for sedation of horses in the UK|needle-shy horse|oral administration of sedatives|intramuscular administration|horses for sedation" {
            $quiz.Add((New-Mcq "Why might oral or intramuscular sedation be considered for a needle-shy horse?" @("To improve safety and handling before intravenous access is attempted", "To replace all monitoring", "Because IV sedation is illegal", "Because horses cannot be sedated intravenously") 0 "Correct. Alternative routes may be useful when handling or initial injection is difficult."))
            $quiz.Add((New-Mcq "When selecting an equine sedative, the clinician should consider the:" @("Procedure, temperament, route, and expected drug effects", "Owner preference only", "Colour of the drug packaging", "Cost with no regard to pharmacology") 0 "Correct. Sedative choice should be tailored to the horse, the procedure, and the route available."))
            break
        }
        "physiotherapists may have|groups that they have membership of|alternative practitioners" {
            $quiz.Add((New-Mcq "Why is it important to understand the qualifications of practitioners involved in equine musculoskeletal care?" @("Training and professional membership affect scope, standards, and referral confidence", "Qualifications are irrelevant if the horse improves", "All practitioners have the same regulation", "Only vets need recognised training") 0 "Correct. Credentials and professional recognition matter when assessing practitioner role and standards."))
            $quiz.Add((New-Mcq "When evaluating someone offering treatment for orthopaedic problems in horses, a key question is whether they have:" @("Recognised training and appropriate professional accountability", "Only a social media following", "Experience with no identifiable qualification", "Access to ultrasound gel") 0 "Correct. Appropriate training and professional accountability are important when assessing practitioners."))
            break
        }
        "purposes, advantages, and limitations of cytological specimens|advantages, and limitations of cytological specimens" {
            $quiz.Add((New-Mcq "What is a key limitation of cytology compared with histopathology?" @("It provides less information about tissue architecture", "It cannot identify inflammatory cells", "It always requires general anaesthesia", "It is slower to obtain than biopsy histology") 0 "Correct. Cytology is useful and rapid, but it provides limited architectural information compared with histopathology."))
            $quiz.Add((New-Mcq "Why do poor smear technique and staining artefact matter in cytology?" @("They can make a diagnostic sample difficult or misleading to interpret", "They improve cell preservation", "They eliminate contamination risk", "They do not affect interpretation") 0 "Correct. Artefact can substantially reduce the value of a cytology sample."))
            break
        }
        "collection of different cytological samples|cytological samples" {
            $quiz.Add((New-Mcq "Why is sample collection technique important in cytology?" @("Poor collection can yield low-cellularity or heavily blood-contaminated samples", "It only changes the label on the slide", "Collection technique does not affect interpretation", "Good staining fully compensates for poor collection") 0 "Correct. Sample collection technique directly affects sample quality and interpretation."))
            $quiz.Add((New-Mcq "A common aim when collecting a cytology sample is to obtain:" @("Adequate intact cells with minimal artefact or contamination", "As much blood contamination as possible", "Only acellular fluid", "A sample without any labelling requirements") 0 "Correct. High-quality cytology depends on obtaining representative intact cells with minimal artefact."))
            break
        }
        "common artefacts in cytological preparations|artefacts in cytological preparations" {
            $quiz.Add((New-Mcq "Why do artefacts matter in cytology?" @("They can mimic disease or obscure genuine pathology", "They improve interpretation", "They only occur in histology", "They are irrelevant if the sample is from a mass") 0 "Correct. Artefacts can mislead interpretation or hide important cellular findings."))
            $quiz.Add((New-Mcq "Which change is most suggestive of preparation artefact rather than true disease?" @("Poor cell preservation and smear distortion across the slide", "A consistent neutrophilic inflammatory infiltrate", "Uniform populations of atypical round cells", "Intracellular bacteria in degenerate neutrophils") 0 "Correct. Distortion and poor preservation are classic preparation artefacts."))
            break
        }
        "staining procedures used in cytological examinations|staining procedures" {
            $quiz.Add((New-Mcq "Why is correct staining technique important in cytology?" @("It improves visualisation of cellular detail and organism recognition", "It replaces the need for good sampling", "It prevents all artefact", "It makes microscope focus unnecessary") 0 "Correct. Appropriate staining helps reveal the cellular detail needed for interpretation."))
            $quiz.Add((New-Mcq "A poorly stained slide is most likely to cause difficulty with:" @("Assessing cell morphology and identifying organisms", "Calculating fluid rates", "Locating peripheral pulses", "Choosing a suture pattern") 0 "Correct. Poor staining makes morphological assessment and organism identification harder."))
            break
        }
        "basic principles for cytological evaluation of samples|cytological evaluation of samples" {
            $quiz.Add((New-Mcq "A sensible first step in cytological evaluation is to assess the:" @("Overall sample quality and cellularity before detailed interpretation", "Patient insurance status", "Need for a blood transfusion", "Colour of the microscope") 0 "Correct. Cytology interpretation starts with sample adequacy and quality."))
            $quiz.Add((New-Mcq "Why is a structured approach useful when evaluating cytology?" @("It reduces the chance of missing important inflammatory or neoplastic features", "It removes the need for experience", "It is only useful in equine cases", "It guarantees a diagnosis in every sample") 0 "Correct. A structured approach improves consistency and reduces oversight."))
            break
        }
        "cytological evidence of inflammation / infection, sepsis, and common neoplasms|cytological evidence of inflammation" {
            $quiz.Add((New-Mcq "Which finding would most strongly support septic inflammation on cytology?" @("Microorganisms associated with inflammatory cells", "Acellular proteinaceous background only", "Uniform epithelial sheets without inflammation", "No cells present") 0 "Correct. Organisms associated with inflammatory cells strongly support septic inflammation."))
            $quiz.Add((New-Mcq "A monomorphic population of atypical cells on cytology raises concern for:" @("Neoplasia", "A perfect normal sample", "Only preparation artefact", "Anaemia") 0 "Correct. A monomorphic atypical cell population is a classic cytological concern for neoplasia."))
            break
        }
        "clinical signs associated with anaemia|diagnostic tests used in the assessment of Red Blood Cell|regenerative anaemia|non-regenerative anaemia|bleeding disorders" {
            $quiz.Add((New-Mcq "Which finding most strongly supports regenerative anaemia rather than non-regenerative anaemia?" @("Evidence of an increased immature red cell response", "A normal marrow response despite blood loss", "A stress leukogram only", "No evidence of erythroid regeneration") 0 "Correct. Regenerative anaemia is characterised by evidence of an appropriate erythroid response."))
            $quiz.Add((New-Mcq "Why is a logical distinction between anaemia and a bleeding disorder important?" @("They may overlap clinically but have different immediate diagnostic priorities", "Because bleeding disorders never cause pallor", "Because anaemia always means immune-mediated disease", "Because both conditions are worked up identically") 0 "Correct. Anaemia and bleeding disorders can coexist but require different diagnostic reasoning."))
            break
        }
        "clinical signs associated with anaemia" {
            $quiz.Add((New-Mcq "Which clinical sign is most consistent with clinically significant anaemia?" @("Pale mucous membranes", "Severe jaundice in every case", "Marked polyphagia as the defining sign", "A pathognomonic skin lesion") 0 "Correct. Pallor is a classic clinical sign of anaemia."))
            $quiz.Add((New-Mcq "Anaemia commonly reduces oxygen delivery to tissues, so affected animals may show:" @("Weakness or exercise intolerance", "Increased hoof growth rate", "Improved stamina", "Consistently increased appetite only") 0 "Correct. Reduced oxygen delivery commonly causes weakness, lethargy, or exercise intolerance."))
            break
        }
        "diagnostic tests used in the assessment of Red Blood Cell \(RBC\) abnormalities|assessment of Red Blood Cell" {
            $quiz.Add((New-Mcq "Which test is particularly useful for distinguishing regenerative from non-regenerative anaemia in species where it is measured?" @("Reticulocyte count", "Buccal mucosal bleeding time", "Capnography", "ACTH stimulation test") 0 "Correct. Reticulocyte counts are central to assessing regenerative response."))
            $quiz.Add((New-Mcq "Assessment of RBC abnormalities commonly includes review of the:" @("Blood smear and red cell indices", "Radiographic positioning only", "Urine sediment only", "ECG only") 0 "Correct. RBC work-up commonly includes smear review and red cell indices."))
            break
        }
        "regenerative anaemia|non-regenerative anaemia" {
            $quiz.Add((New-Mcq "Which finding most strongly supports regenerative anaemia?" @("An increased immature erythrocyte response", "Persistently absent regeneration despite time for response", "An isolated thrombocytosis", "A stress leukogram only") 0 "Correct. Regenerative anaemia is characterised by an appropriate erythroid response."))
            $quiz.Add((New-Mcq "Why is distinguishing regenerative from non-regenerative anaemia clinically useful?" @("It changes the differential diagnoses and next diagnostic steps", "It only affects the colour of the blood smear", "It has no effect on case management", "Both categories always have the same causes") 0 "Correct. Regenerative status is central to narrowing the cause of anaemia."))
            break
        }
        "clinical signs associated with bleeding disorders|differential diagnoses for bleeding disorders" {
            $quiz.Add((New-Mcq "Which finding is more suggestive of a bleeding disorder than simple anaemia alone?" @("Petechiation or spontaneous bruising", "Mild exercise intolerance", "Pallor by itself", "A low reticulocyte count") 0 "Correct. Petechiae and ecchymoses are classic signs of haemostatic failure."))
            $quiz.Add((New-Mcq "When building differentials for a bleeding disorder, a major first distinction is whether the problem involves:" @("Primary or secondary haemostasis", "Only the liver", "Only red cell production", "Only kidney concentration") 0 "Correct. Bleeding disorder work-up often starts by distinguishing primary from secondary haemostatic defects."))
            break
        }
        "White Blood Cell \(WBC\) abnormalities|leukopenia|leukocytosis|leukogram patterns|assessment of WBC abnormalities" {
            $quiz.Add((New-Mcq "Leukopenia is best defined as:" @("A decrease in circulating white blood cells", "A decrease in red blood cells", "An increase in platelets", "A reduction in plasma protein only") 0 "Correct. Leukopenia refers to a reduced white blood cell count."))
            $quiz.Add((New-Mcq "Recognising a leukogram pattern is useful because it can help indicate:" @("The type of inflammatory, stress, or marrow-related process present", "The exact blood type of the patient", "Joint congruity on radiographs", "The need for sutures") 0 "Correct. Leukogram patterns help interpret the likely underlying pathophysiology."))
            break
        }
        "White Blood Cell \(WBC\) abnormalities|common White Blood Cell" {
            $quiz.Add((New-Mcq "Leukocytosis means:" @("An increased white blood cell count", "An increased red blood cell count", "A reduced platelet count", "A reduced packed cell volume") 0 "Correct. Leukocytosis is an increase in white blood cells."))
            $quiz.Add((New-Mcq "Why are WBC abnormalities clinically useful?" @("They can reflect inflammation, infection, stress, or marrow disease", "They only matter in transfusion cases", "They are unrelated to pathology", "They replace the need for blood smear review") 0 "Correct. WBC abnormalities often reflect important underlying pathophysiology."))
            break
        }
        "diagnostic tests used in the assessment of WBC abnormalities" {
            $quiz.Add((New-Mcq "Which investigation is especially useful when assessing WBC abnormalities beyond the automated count?" @("Blood smear review", "Radiography of the pelvis", "Urine specific gravity alone", "Pulse oximetry") 0 "Correct. Smear review is important for confirming and characterising WBC abnormalities."))
            $quiz.Add((New-Mcq "Why is smear review valuable in WBC assessment?" @("It helps identify toxic change, immature cells, and abnormal morphology", "It replaces all counting methods", "It is only needed in birds", "It cannot add clinically useful information") 0 "Correct. Smear review adds morphological information that automated counts cannot provide."))
            break
        }
        "differential diagnoses for leukopenia and leukocytosis" {
            $quiz.Add((New-Mcq "Leukopenia may occur when white blood cells are:" @("Consumed, redistributed, or inadequately produced", "Always overproduced", "Unaffected by marrow disease", "Only trapped in the spleen in every case") 0 "Correct. Leukopenia can result from decreased production, increased use, or shifts in distribution."))
            $quiz.Add((New-Mcq "Leukocytosis most often reflects:" @("An inflammatory, stress-related, or neoplastic process", "Only dehydration", "A lower white cell production rate", "A bleeding disorder alone") 0 "Correct. Leukocytosis often reflects inflammation, stress responses, or neoplasia."))
            break
        }
        "common leukogram patterns and explain their clinical significance" {
            $quiz.Add((New-Mcq "Why is recognition of a stress leukogram useful?" @("It helps separate stress-related change from inflammatory disease patterns", "It proves sepsis in every case", "It replaces clinical context", "It is only relevant in cattle") 0 "Correct. Recognising a stress leukogram helps interpretation in clinical context."))
            $quiz.Add((New-Mcq "A left shift on a leukogram usually suggests:" @("Increased demand for neutrophils associated with inflammation", "A red cell regeneration response", "Improved platelet function", "Normal hydration status") 0 "Correct. A left shift indicates increased release of immature neutrophils, often due to inflammation."))
            break
        }
        "moral and clinical duty to use blood products responsibly|blood products that are widely available|blood types|incompatible blood type|transfusion reaction|monitored for during a transfusion" {
            $quiz.Add((New-Mcq "Why is blood typing and compatibility assessment important before transfusion?" @("Incompatible blood can trigger severe or fatal transfusion reactions", "It only affects storage time", "It is irrelevant in dogs and cats", "It matters only after the transfusion has finished") 0 "Correct. Compatibility is essential because incompatible transfusions can be dangerous or fatal."))
            $quiz.Add((New-Mcq "During a transfusion, the patient should be monitored primarily for:" @("Evidence of a transfusion reaction or deterioration", "Only appetite changes the next day", "Joint laxity", "Local wound contracture") 0 "Correct. Careful monitoring is needed to detect reactions early and respond appropriately."))
            break
        }
        "moral and clinical duty to use blood products responsibly" {
            $quiz.Add((New-Mcq "Why is there a duty to use blood products responsibly?" @("They are limited biological resources and carry meaningful patient risk", "They are unlimited and risk free", "They are only used for convenience", "Compatibility is optional if stock is low") 0 "Correct. Blood products are limited resources and can harm patients if used inappropriately."))
            $quiz.Add((New-Mcq "Responsible use of blood products means transfusing when there is a:" @("Clear clinical indication rather than routine use", "Desire to increase PCV in every mildly unwell patient", "Need to use expiring stock", "Normal haematology profile") 0 "Correct. Transfusion decisions should be based on clinical indication and benefit-risk balance."))
            break
        }
        "blood products that are widely available|most commonly use blood products" {
            $quiz.Add((New-Mcq "Why is it important to distinguish between whole blood and component therapy?" @("Different products provide different therapeutic benefits and risks", "They contain exactly the same useful components in every case", "Component therapy is never used in veterinary practice", "Whole blood is always the best choice") 0 "Correct. Product choice should match what the patient actually needs."))
            $quiz.Add((New-Mcq "A packed red cell product is used primarily to:" @("Improve oxygen-carrying capacity", "Provide clotting factors as the main goal", "Sedate the patient", "Correct hypoglycaemia") 0 "Correct. Packed red cells are given mainly to improve oxygen-carrying capacity."))
            break
        }
        "clinically relevant blood types|blood types for species that most commonly receive blood transfusions" {
            $quiz.Add((New-Mcq "Why are blood types clinically important in transfusion medicine?" @("Mismatched blood groups increase the risk of transfusion reactions", "They only affect coat colour", "They are irrelevant after donor screening", "They matter only in horses") 0 "Correct. Blood group incompatibility can trigger serious transfusion reactions."))
            $quiz.Add((New-Mcq "Before giving blood to a species with clinically important blood groups, the clinician should consider:" @("Compatibility and blood type where relevant", "Only bodyweight", "Only sedation route", "Only whether the donor is male or female") 0 "Correct. Compatibility assessment is central to safe transfusion practice."))
            break
        }
        "incompatible blood type|potentially fatal transfusion reactions" {
            $quiz.Add((New-Mcq "Why can incompatible blood cause a severe transfusion reaction?" @("The recipient may mount an immune reaction against donor erythrocytes", "It always causes sedation instead", "It only changes platelet numbers", "It has no effect if given slowly") 0 "Correct. Incompatible erythrocytes can trigger dangerous immune-mediated reactions."))
            $quiz.Add((New-Mcq "An acute haemolytic transfusion reaction is dangerous because it can lead to:" @("Rapid clinical deterioration and potentially fatal consequences", "Guaranteed improvement in oxygen delivery", "A normal temperature rise only", "Improved clotting in every case") 0 "Correct. Acute transfusion reactions can be severe and life-threatening."))
            break
        }
        "monitored for during a transfusion|clinical signs associated with a transfusion reaction" {
            $quiz.Add((New-Mcq "During a transfusion, why is frequent monitoring important?" @("Reactions can develop during administration and require prompt intervention", "Only the volume in the bag matters", "Monitoring begins only after the transfusion ends", "Blood products are completely risk free once started") 0 "Correct. Transfusion reactions can begin during administration, so early detection matters."))
            $quiz.Add((New-Mcq "If a transfusion reaction is suspected, the immediate priority is to:" @("Stop or pause the transfusion and assess the patient", "Increase the transfusion rate", "Ignore mild signs until the bag is finished", "Give another blood product immediately") 0 "Correct. Suspected transfusion reactions require prompt reassessment and interruption of administration."))
            break
        }
        "biomechanical benefit to athletic species such as the horse of having the muscles of the limb located over the trunk rather than on the distal limb" {
            $quiz.Add((New-Mcq "Why is having more muscle mass proximally and less distally advantageous in athletic species?" @("It reduces distal limb inertia and improves movement efficiency", "It increases the weight of the distal limb to improve swing speed", "It removes the need for tendons", "It has no biomechanical effect") 0 "Correct. A lighter distal limb reduces inertia and improves locomotor efficiency."))
            $quiz.Add((New-Mcq "In the horse, long tendons extending distally allow the limb to:" @("Transmit force efficiently while keeping the distal limb relatively light", "Become independent of the trunk musculature", "Avoid all tendon injury", "Eliminate elastic energy storage") 0 "Correct. Proximal muscle mass with distal tendons helps efficient movement by reducing distal limb mass."))
            break
        }
        "time frame for tendon healing" {
            $quiz.Add((New-Mcq "Why is tendon healing usually prolonged compared with many soft tissues?" @("Tendon is relatively poorly vascularised and remodels slowly", "Tendon has no collagen", "It is unaffected by loading", "It heals fully in a few days") 0 "Correct. Tendon healing is slow because tendon has limited vascularity and requires prolonged remodelling."))
            $quiz.Add((New-Mcq "A key clinical implication of slow tendon healing is that:" @("Return to work must be controlled to reduce reinjury risk", "Exercise intensity should be maximised early", "Scar tissue is immediately equivalent to normal tendon", "Rehabilitation is unnecessary once pain settles") 0 "Correct. Controlled rehabilitation is important because repaired tendon remains vulnerable for a prolonged period."))
            break
        }
        "ultrasonographic image of the check ligament with regard to its orientation and describe how artefacts can mimic lesions" {
            $quiz.Add((New-Mcq "Why is probe orientation critical when scanning a tendon or ligament?" @("Anisotropy can create false hypoechoic areas that mimic lesions", "It determines the patient's blood pressure", "It eliminates the need for clipping", "It is irrelevant once the probe touches the skin") 0 "Correct. Incorrect probe angle can create anisotropy and falsely suggest pathology."))
            $quiz.Add((New-Mcq "If a suspected tendon lesion disappears when the probe angle is adjusted, the most likely explanation is:" @("Ultrasound artefact rather than a true lesion", "Immediate tendon healing", "A nerve block effect", "Improved clotting") 0 "Correct. A change that disappears with probe-angle correction is more consistent with artefact than genuine tissue damage."))
            break
        }
        "Introduction to Autonomic Nervous System Pharmacology|Sympathomimetics|Sympatholytics|Parasympathomimetics|Parasympatholytics" {
            $quiz.Add((New-Mcq "Which drug class would directly increase sympathetic effects such as heart rate or vasoconstriction depending on receptor targeted?" @("Sympathomimetics", "Parasympatholytics", "Anticoagulants", "Fibrinolytics") 0 "Correct. Sympathomimetics mimic sympathetic nervous system activity at adrenergic receptors."))
            $quiz.Add((New-Mcq "Atropine and glycopyrrolate are best classified as:" @("Parasympatholytics", "Sympatholytics", "Sympathomimetics", "Immunosuppressants") 0 "Correct. Atropine and glycopyrrolate are antimuscarinic parasympatholytic drugs."))
            break
        }
        "Immunomodulation Pharmacology|immunosuppressive therapy|glucocorticoids|ciclosporin|azathioprine|chlorambucil|leflunomide|mycophenolate|cytokine therapy|monoclonal antibody therapy|JAK inhibitors" {
            $quiz.Add((New-Mcq "When choosing immunosuppressive therapy, why must adverse effects be considered alongside indication?" @("These drugs can cause clinically important complications as well as therapeutic benefit", "Immunosuppressive drugs are risk free", "Choice depends only on tablet size", "Side effects only matter in people") 0 "Correct. Immunosuppressive therapy must balance likely benefit against potentially important adverse effects."))
            $quiz.Add((New-Mcq "Glucocorticoids and ciclosporin are both used because they can:" @("Suppress inappropriate immune activity in selected diseases", "Provide immediate antibacterial action", "Replace all diagnostic investigation", "Act as fibrinolytic agents") 0 "Correct. These drugs are used to suppress inappropriate or excessive immune responses in selected cases."))
            break
        }
        "Introduction to Exotic Animal Anaesthesia|exotic species|small mammals, reptiles and birds" {
            $quiz.Add((New-Mcq "Why is anaesthesia often higher risk in exotic species than in dogs and cats?" @("Species-specific physiology, size, and husbandry factors can complicate management", "Exotic species cannot be monitored", "Anaesthetic drugs cannot be used in exotics", "Airway management is never possible") 0 "Correct. Exotic species often carry higher risk because of their physiology, size, and species-specific anaesthetic considerations."))
            $quiz.Add((New-Mcq "Why must anaesthetic plans for birds, reptiles, and small mammals be species specific?" @("Normal physiology and practical handling differ substantially between groups", "All exotic species respond identically", "Only bodyweight changes between species", "Species differences matter only at recovery") 0 "Correct. Anaesthetic planning in exotics must account for major species-specific physiological and practical differences."))
            break
        }
        "Anaesthesia and the Environment|global warming potential|sustainable anaesthetic practices|lower carbon anaesthesia|lower flow|low flow anaesthesia|waste hierarchy|Reusable vs single use items" {
            $quiz.Add((New-Mcq "Why does fresh gas flow matter environmentally during inhalational anaesthesia?" @("Higher flow rates can increase volatile anaesthetic waste and carbon impact", "Fresh gas flow only changes the ECG trace", "Lower flow always makes anaesthesia unsafe", "Environmental impact comes only from IV drugs") 0 "Correct. Higher fresh gas flows can increase waste of volatile agents and worsen environmental impact."))
            $quiz.Add((New-Mcq "A lower-carbon anaesthetic approach aims to:" @("Reduce avoidable environmental impact while maintaining patient safety", "Avoid all inhalational agents regardless of context", "Ignore the waste hierarchy", "Use single-use items whenever possible without review") 0 "Correct. Lower-carbon anaesthesia focuses on reducing environmental impact without compromising safe care."))
            break
        }
        "Drugs Affecting Haemostasis|Vitamin K|haemostatic agents|prevent clotting|fibrinolysis|blood clotting and the resolution of the clot" {
            $quiz.Add((New-Mcq "Vitamin K is used in coumarin rodenticide toxicity because it supports:" @("Synthesis of functional clotting factors", "Platelet destruction", "Immediate fibrinolysis", "Direct vasoconstriction only") 0 "Correct. Vitamin K supports production of functional clotting factors impaired by coumarin toxicity."))
            $quiz.Add((New-Mcq "Which group of drugs is used when the clinical goal is to prevent inappropriate clot formation?" @("Anticoagulants or antithrombotic agents", "Haemostatic agents", "Sedatives", "Antimuscarinics") 0 "Correct. Drugs used to prevent clotting are anticoagulant or antithrombotic agents."))
            break
        }
        "afferent, efferent, glial, tract, ganglia and nucleus|anatomical and functional divisions of the nervous system|neuroglia of the CNS|typical peripheral nerve|typical spinal nerve|parasympathetic nervous system|vagus nerve|sympathetic nervous system|reflex arc" {
            $quiz.Add((New-Mcq "In neuroanatomy, an afferent pathway carries information:" @("Toward the central nervous system", "Away from the central nervous system to effectors", "Only within muscle tissue", "Only between endocrine glands") 0 "Correct. Afferent pathways carry sensory information toward the CNS."))
            $quiz.Add((New-Mcq "The vagus nerve is clinically important largely because it provides major parasympathetic input to:" @("Thoracic and abdominal viscera", "The distal limb only", "The meninges only", "The retina only") 0 "Correct. The vagus nerve is a major parasympathetic nerve to thoracic and abdominal viscera."))
            break
        }
        "Drugs and the law|regulation of veterinary medicines|distribution categories for veterinary medicines|suitably qualified person|storage and disposal of veterinary medicines|suspect adverse event|controlled drugs" {
            $quiz.Add((New-Mcq "Why are veterinary medicines regulated?" @("To protect animal, human, and environmental safety while controlling lawful use", "Only to increase cost", "Because efficacy is irrelevant", "Only to regulate pet food") 0 "Correct. Medicine regulation exists to support safe, effective, and lawful use."))
            $quiz.Add((New-Mcq "A suspected adverse reaction to a veterinary medicine should be:" @("Recognised and reported through the appropriate reporting process", "Ignored if it seems unusual", "Recorded only if the owner insists", "Managed by stopping all future prescribing permanently") 0 "Correct. Suspected adverse reactions should be recognised and reported appropriately."))
            break
        }
        "Blood Transfusion : Part B|Identify reputable sources of information on veterinary transfusion therapy|transfusion therapy plan" {
            $quiz.Add((New-Mcq "When planning transfusion therapy, a reputable information source is valuable because it helps the clinician:" @("Choose evidence-based products, monitoring, and compatibility steps", "Avoid checking compatibility", "Replace case assessment entirely", "Ignore species-specific guidance") 0 "Correct. Reliable transfusion resources support evidence-based and species-appropriate planning."))
            $quiz.Add((New-Mcq "A sensible transfusion plan should match the product chosen to the patient's:" @("Clinical need and likely benefit-risk balance", "Owner preference alone", "Coat colour", "Need for sedation only") 0 "Correct. Product choice should reflect the patient's problem and the expected benefit-risk balance."))
            break
        }
        "Mobility Matters|mobility score|lameness in cattle|lame cow|foot trimming crush|licensed sedatives for cattle|licensed local anaesthetic for cattle|paraprofessional in farm animal practice|ethical approval is essential|experimental hypothesis|null hypotheses|unbiased, random or pseudo-random|multiple outcome variables|non-parametric tests|chi-squared test|Mann-Whitney test|regression analysis|summary statistics|confidence intervals|critical errors might be made in study design|bias makes a difference in research|digital dermatitis|antimicrobial usage can be minimised in farm animal practice" {
            $quiz.Add((New-Mcq "Why is structured mobility scoring useful on farm?" @("It gives a more standardised way to identify and monitor lameness", "It replaces all examination of the feet", "It is only useful in research and not practice", "It has no effect on herd-level monitoring") 0 "Correct. Mobility scoring helps identify and monitor lameness more consistently."))
            $quiz.Add((New-Mcq "When assessing lameness control on a farm, why do prevalence and incidence both matter?" @("They describe different aspects of disease burden and new case occurrence", "They always mean the same thing", "Only incidence matters in clinical practice", "Neither has value if mobility scoring is used") 0 "Correct. Prevalence and incidence measure different aspects of lameness within the herd."))
            break
        }
        "Equine Distal Limb|The Lame Horse|palmar digital|abaxial sesamoid|deep branch of the lateral palmar nerve|tendon sheath|stay apparatus|reciprocal apparatus|equine distal limb" {
            $quiz.Add((New-Mcq "Why are distal limb nerve blocks useful in the lame horse investigation?" @("They help localise the source of pain by sequential desensitisation", "They strengthen the suspensory ligament", "They replace imaging in every case", "They only assess vascular supply") 0 "Correct. Sequential nerve blocks help localise pain to specific anatomical regions."))
            $quiz.Add((New-Mcq "The equine stay apparatus is important because it helps the horse to:" @("Support weight with reduced muscular effort when standing", "Increase carpal flexion during gallop only", "Eliminate all tendon strain", "Prevent distal limb innervation") 0 "Correct. The stay apparatus helps the horse maintain stance with less continuous muscular effort."))
            break
        }
        "Fluid Therapy 3 Decision Making" {
            $quiz.Add((New-Mcq "A crystalloid solution is best described as a fluid containing:" @("Small solutes that readily move across semipermeable membranes", "Only large protein molecules", "Only glucose and no electrolytes", "Only lipid droplets") 0 "Correct. Crystalloids contain small solutes that distribute relatively freely across fluid compartments."))
            $quiz.Add((New-Mcq "Why must fluid therapy plans be adjusted for acid-base and electrolyte disturbances?" @("Because the wrong fluid or supplement can worsen the abnormality", "Because fluid choice has no biochemical relevance", "Because potassium chloride corrects every problem", "Because isotonic fluids are always sufficient") 0 "Correct. Fluid choice and supplementation should reflect the patient's acid-base and electrolyte status."))
            break
        }
        "How do you Monitor General Anaesthesia|monitor general anaesthesia|capnography|pulse oximetry|blood pressure|anaesthetic record|monitoring body temperature" {
            $quiz.Add((New-Mcq "Why is anaesthetic monitoring essential?" @("It helps detect physiological change early so problems can be corrected promptly", "It replaces clinical judgement", "It is only needed during recovery", "It makes record keeping unnecessary") 0 "Correct. Monitoring is essential because it allows early recognition and correction of developing problems."))
            $quiz.Add((New-Mcq "An anaesthetic record is valuable mainly because it:" @("Documents trends, interventions, and patient responses over time", "Replaces direct patient observation", "Is only used for billing", "Removes the need for repeated monitoring") 0 "Correct. Anaesthetic records help track trends and interventions throughout the procedure."))
            break
        }
        "Clinical Pathology: Approach to the PUPD Patient|polyuria and polydipsia|electrolyte|energy metabolism|pancreas|liver|gastrointestinal tract|kidneys" {
            $quiz.Add((New-Mcq "In a PUPD work-up, why are biochemistry and electrolytes important?" @("They help narrow differential diagnoses and guide further testing", "They are only useful after imaging", "They replace urine testing", "They are unrelated to kidney or endocrine disease") 0 "Correct. Biochemistry and electrolyte data are key to narrowing causes of PUPD and planning the next diagnostic steps."))
            $quiz.Add((New-Mcq "Interpreting sodium, potassium, chloride, and calcium changes matters because these abnormalities can:" @("Reflect underlying disease and influence case management", "Be ignored if the patient is drinking more", "Only occur in horses", "Replace the need for a differential list") 0 "Correct. Electrolyte and mineral disturbances provide important diagnostic and management information."))
            break
        }
        "Incisions and Retractions|Halsted" {
            $quiz.Add((New-Mcq "Halsted's principles of surgery are intended primarily to:" @("Reduce tissue trauma and support better healing", "Increase tissue handling as much as possible", "Replace asepsis", "Eliminate the need for haemostasis") 0 "Correct. Halsted's principles aim to minimise tissue trauma and support optimal healing."))
            $quiz.Add((New-Mcq "Good tissue handling and effective haemostasis matter because they help:" @("Limit surgical trauma and reduce complications", "Increase infection risk", "Delay wound healing intentionally", "Remove the need for planning incisions") 0 "Correct. Careful handling and haemostasis help minimise trauma and complications."))
            break
        }
        "What do you do when things aren't going to plan during anaesthesia|SpO2|tachycardia|bradycardia|hypotension|anaesthetic accidents" {
            $quiz.Add((New-Mcq "If SpO2 falls during anaesthesia, the correct immediate priority is to:" @("Assess the patient, airway, breathing, and oxygen delivery promptly", "Ignore it until the end of surgery", "Record it and continue without action", "Assume the monitor is always wrong") 0 "Correct. Falling SpO2 requires prompt assessment of the patient, airway, ventilation, and oxygen supply."))
            $quiz.Add((New-Mcq "Why do anaesthetic accidents still occur in practice?" @("Multiple patient, drug, equipment, and human factors can interact", "Only because anaesthetics are inherently unpredictable", "Only because monitors fail", "Because prevention strategies do not exist") 0 "Correct. Anaesthetic accidents are multifactorial, which is why prevention and monitoring are so important."))
            break
        }
        "Basic Suturing Skills|square knot|simple interrupted suture|Mayo-Hagar|Rat-toothed forceps|safe handling of needles" {
            $quiz.Add((New-Mcq "Why is a square knot preferred over an insecure knot configuration?" @("It is more stable and less likely to slip when tied correctly", "It always uses fewer throws", "It removes the need for tissue handling", "It is only cosmetic") 0 "Correct. A properly tied square knot is more stable and less likely to slip."))
            $quiz.Add((New-Mcq "Safe needle handling is important mainly because it helps prevent:" @("Needlestick injury and tissue damage", "All haemorrhage", "The need for forceps", "Any requirement for sterility") 0 "Correct. Safe handling reduces needlestick injury risk and helps avoid unnecessary tissue trauma."))
            break
        }
        "Imaging Practical|ultrasound transducer|radiation safety|x-ray machine" {
            $quiz.Add((New-Mcq "Why does correct patient positioning matter in practical radiography?" @("It determines whether the view is diagnostically interpretable", "It only affects patient comfort", "It has no effect if exposure is high enough", "It removes the need for anatomy knowledge") 0 "Correct. Correct positioning is essential for diagnostic radiographic interpretation."))
            $quiz.Add((New-Mcq "Changing the orientation of an ultrasound transducer is useful because it allows you to:" @("Acquire different imaging planes through the same region", "Increase ionising radiation exposure", "Replace the need for probe contact", "Eliminate image artefacts entirely") 0 "Correct. Probe orientation determines the imaging plane obtained."))
            break
        }
        "General Pathology - cell and tissue responses" {
            $quiz.Add((New-Mcq "A key distinction between reversible and irreversible cell injury is whether the cell can:" @("Recover normal function and structure", "Undergo any swelling", "Contain mitochondria", "Interact with extracellular fluid") 0 "Correct. The key difference is whether recovery is possible or cell death will follow."))
            $quiz.Add((New-Mcq "Why are intracellular calcium excess and free radicals important in pathology?" @("They can amplify cell injury and contribute to cell death", "They only affect cartilage growth", "They are always protective", "They are irrelevant once injury begins") 0 "Correct. Excess intracellular calcium and free radicals contribute importantly to cellular injury."))
            break
        }
        "Equine Sedation and Anaesthesia in the Field|horses for sedation|xylazine|detomidine|romifidine|field" {
            $quiz.Add((New-Mcq "Why is field anaesthesia in horses considered especially high risk?" @("Patient size, induction/recovery challenges, and environment all add risk", "Because horses cannot be sedated", "Because airway management is impossible", "Because monitoring is never available") 0 "Correct. Equine field anaesthesia is high risk because of the horse's size, environment, and induction/recovery challenges."))
            $quiz.Add((New-Mcq "Alpha-2 agonists such as xylazine or detomidine are commonly used in horses mainly because they provide:" @("Sedation and analgesic support", "General anaesthesia alone for major surgery", "Antibacterial cover", "Fluid replacement") 0 "Correct. Alpha-2 agonists are widely used for equine sedation and some analgesic support."))
            break
        }
        "How do you manage the recovery phase and care for the animal post-operatively|recovery period|extubate|post-operative complications|IV catheter" {
            $quiz.Add((New-Mcq "Why is the recovery period a critical phase of anaesthesia?" @("Complications can still occur even after the procedure has finished", "Monitoring is no longer needed after surgery", "Extubation can be done at any time", "Physiology always normalises immediately") 0 "Correct. Recovery is a high-risk phase and patients still require close observation."))
            $quiz.Add((New-Mcq "Post-operative monitoring should continue because it helps identify problems such as:" @("Airway compromise, hypothermia, pain, or delayed recovery", "Only skin colour variation", "Bone remodelling changes", "Changes that are never clinically relevant") 0 "Correct. Continued monitoring helps detect airway, temperature, pain, and recovery problems."))
            break
        }
        "Equine Foot|hoof|foot conformation" {
            $quiz.Add((New-Mcq "Why is hoof structure so important clinically?" @("Hoof components and conformation strongly influence weight bearing and limb function", "The hoof is unrelated to locomotion", "Hoof growth rate has no practical relevance", "Only the frog contributes to function") 0 "Correct. Hoof structure and conformation are central to support, locomotion, and pathology."))
            $quiz.Add((New-Mcq "Knowledge of hoof vascular and nerve supply is important because it helps with:" @("Understanding pain, pathology, and clinical procedures involving the foot", "Replacing the need for foot examination", "Predicting fluid therapy needs", "Choosing antibiotics only") 0 "Correct. Vascular and nerve anatomy is important for understanding pain and managing foot disease."))
            break
        }
        "Models of Business and Business Finance|business models|types of finance" {
            $quiz.Add((New-Mcq "Why does understanding veterinary business models matter?" @("Different ownership structures affect decision-making, finance, and practice operation", "It has no relevance to professional life", "Only accountants need it", "It replaces clinical governance") 0 "Correct. Business models influence how veterinary practices are organised and financed."))
            $quiz.Add((New-Mcq "Why is finance knowledge relevant in veterinary business?" @("Practices need to understand funding and financial planning to operate sustainably", "Finance is unrelated to service delivery", "Only large corporate practices use finance", "Clinical work removes all need for budgeting") 0 "Correct. Financial understanding matters for sustainability and decision-making in practice."))
            break
        }
        "Local and Regional Anaesthesia|epidural anaesthesia|topical, regional" {
            $quiz.Add((New-Mcq "A major advantage of local or regional anaesthesia is that it can:" @("Provide targeted analgesia while reducing reliance on systemic drugs", "Replace all aseptic technique", "Eliminate the need for anatomical knowledge", "Guarantee unconsciousness") 0 "Correct. Local and regional techniques provide targeted analgesia and can reduce systemic drug requirements."))
            $quiz.Add((New-Mcq "Why is anatomical knowledge essential for regional anaesthesia?" @("Success depends on accurate placement relative to relevant nerves or spaces", "Only the drug dose matters", "Technique matters only in horses", "It is irrelevant if sedation is used") 0 "Correct. Regional anaesthesia relies on accurate placement relative to anatomy."))
            break
        }
        "Farm Animal Sedation and Local Anaesthesia|farm animal species and companion animals" {
            $quiz.Add((New-Mcq "Why is farm animal sedation not simply identical to companion animal sedation?" @("Species differences affect pharmacodynamics, handling, and practical technique", "All alpha-2 agonists act identically in every species", "Only dose volume changes", "Local anaesthesia is never used in farm species") 0 "Correct. Species differences alter drug effects and practical management."))
            $quiz.Add((New-Mcq "Local anaesthesia is especially useful in farm animal practice because it can:" @("Support standing procedures while limiting the need for general anaesthesia", "Replace restraint in every case", "Eliminate all welfare concerns", "Be used without anatomical knowledge") 0 "Correct. Local techniques are often valuable for standing procedures in farm animals."))
            break
        }
        "Further Clinical Skills|sterile dressing|paw bandage|teat preparation|milk sample|intramammary infusion|blood sample|vacutainer" {
            $quiz.Add((New-Mcq "Why is sterility important during sample collection or intramammary treatment?" @("Poor technique can contaminate the sample or introduce infection", "It only matters in laboratory settings", "It has no effect if gloves are worn", "It is irrelevant when using a vacutainer") 0 "Correct. Sterile technique helps avoid contamination and iatrogenic infection."))
            $quiz.Add((New-Mcq "A bandage or dressing should be applied with the aim of:" @("Protecting tissues while avoiding unnecessary pressure or trauma", "Always maximising compression", "Covering landmarks so they cannot be checked", "Replacing the need for wound assessment") 0 "Correct. Dressings and bandages should protect tissues without causing additional injury."))
            break
        }
        "general composition of connective tissue" {
            $quiz.Add((New-Mcq "Which component is a major fibrous element of connective tissue extracellular matrix?" @("Collagen", "Haemoglobin", "Bile pigment", "Myosin only") 0 "Correct. Collagen is a major fibrous component of connective tissue matrix."))
            $quiz.Add((New-Mcq "Compared with bone, which connective tissue is typically much less vascular and slower to heal?" @("Tendon", "Blood", "Liver", "Marrow") 0 "Correct. Tendons are relatively poorly vascularised and heal slowly."))
            break
        }
        "three main types of cartilage" {
            $quiz.Add((New-Mcq "Which cartilage type forms most articular cartilage in synovial joints?" @("Elastic cartilage", "Hyaline cartilage", "Fibrocartilage", "Calcified fibroelastic tissue") 1 "Correct. Hyaline cartilage is the standard articular cartilage type."))
            $quiz.Add((New-Mcq "Which cartilage type is classically found in the external ear?" @("Fibrocartilage", "Elastic cartilage", "Hyaline cartilage", "Woven cartilage") 1 "Correct. Elastic cartilage is found in structures such as the pinna."))
            break
        }
        "injectable agents|euthanasia|propofol|alfaxalone|ketamine" {
            $quiz.Add((New-Mcq "Ketamine produces anaesthetic effects mainly through antagonism of which receptor?" @("NMDA receptor", "Beta-1 receptor", "Muscarinic M2 receptor", "GABA breakdown enzyme") 0 "Correct. Ketamine is primarily an NMDA receptor antagonist."))
            $quiz.Add((New-Mcq "Which injectable anaesthetic is commonly used for induction and acts mainly by enhancing GABA-mediated inhibition?" @("Propofol", "Atropine", "Morphine", "Lidocaine") 0 "Correct. Propofol is a common induction agent and mainly enhances GABA-mediated inhibitory signalling."))
            break
        }
        "pharmacokinetics and pharmacodynamics.*injectable anaesthetics|time to peak effect|biotransformation|elimination|duration of effect" {
            $quiz.Add((New-Mcq "Which pharmacokinetic term refers to how quickly a drug reaches its highest concentration or clinical effect?" @("Time to peak effect", "Biotransformation", "Elimination half-life only", "Potency index") 0 "Correct. Time to peak effect describes how quickly peak effect is reached."))
            $quiz.Add((New-Mcq "Biotransformation of an injectable anaesthetic refers mainly to:" @("Its metabolism into other compounds", "Its packaging in the drug cupboard", "Only its renal excretion", "Only its plasma protein binding") 0 "Correct. Biotransformation refers to metabolic conversion of the drug."))
            break
        }
        "ideal injectable anaesthetic" {
            $quiz.Add((New-Mcq "Which property would fit an ideal injectable anaesthetic?" @("Predictable onset and recovery", "Marked cumulative depression after every dose", "No dose-response relationship", "Severe tissue irritation by design") 0 "Correct. Predictable onset and recovery are desirable features of an ideal injectable anaesthetic."))
            $quiz.Add((New-Mcq "Why might no single injectable drug perfectly meet every ideal criterion?" @("Because desirable effects and adverse effects often trade off against each other", "Because injectable drugs cannot cause unconsciousness", "Because only inhalational agents can be potent", "Because anaesthetics are not dose dependent") 0 "Correct. Anaesthetic drugs involve trade-offs between desired and unwanted effects."))
            break
        }
        "major unwanted effects of propofol, alfaxalone and ketamine|unwanted effects of propofol|unwanted effects of alfaxalone|unwanted effects of ketamine" {
            $quiz.Add((New-Mcq "Which adverse effect is a well-recognised concern with propofol at induction doses?" @("Respiratory depression or apnoea", "Severe bone sclerosis", "Marked stimulation of joint fluid", "Permanent cartilage calcification") 0 "Correct. Propofol can cause notable respiratory depression or apnoea."))
            $quiz.Add((New-Mcq "Ketamine differs from many other injectable anaesthetics because it commonly preserves or increases:" @("Sympathetic tone", "Synovial fluid production only", "Cutaneous wound strength", "Platelet consumption") 0 "Correct. Ketamine tends to preserve sympathetic tone relative to many other induction agents."))
            break
        }
        "inhalational agent|isoflurane|sevoflurane|blood/gas partition coefficient" {
            $quiz.Add((New-Mcq "A lower blood-gas partition coefficient usually means an inhalational agent will:" @("Induce and recover more slowly", "Induce and recover more quickly", "Cause no cardiorespiratory effects", "Stop needing vaporisers") 1 "Correct. Lower blood-gas solubility is associated with faster onset and recovery."))
            $quiz.Add((New-Mcq "Which statement about isoflurane and sevoflurane is most accurate?" @("They are injectable induction agents", "They are inhalational agents used to maintain anaesthesia", "They are local anaesthetics", "They are NSAIDs used peri-operatively") 1 "Correct. Isoflurane and sevoflurane are inhalational anaesthetics commonly used for maintenance."))
            break
        }
        "\bMAC\b|minimum alveolar concentration" {
            $quiz.Add((New-Mcq "Minimum Alveolar Concentration (MAC) is best understood as a measure of:" @("Inhalational anaesthetic potency", "Analgesic duration only", "Protein binding in plasma", "The speed of surgical wound healing") 0 "Correct. MAC is a standard measure of inhalational anaesthetic potency."))
            $quiz.Add((New-Mcq "If an inhalational agent has a lower MAC, it is generally:" @("Less potent", "More potent", "Shorter acting because of renal clearance", "Unable to produce anaesthesia") 1 "Correct. Lower MAC indicates greater potency."))
            break
        }
        "factors that affect MAC" {
            $quiz.Add((New-Mcq "Which factor commonly decreases MAC?" @("Concurrent administration of sedative or analgesic drugs", "Anxiety-free inhalational induction", "Using a vaporiser", "Higher inspired oxygen fraction alone") 0 "Correct. Sedatives and analgesics commonly reduce MAC requirements."))
            $quiz.Add((New-Mcq "Why does MAC matter clinically?" @("It helps guide inhalational anaesthetic requirement", "It predicts tendon healing", "It measures blood loss", "It replaces patient monitoring") 0 "Correct. MAC helps interpret and compare inhalational anaesthetic requirements."))
            break
        }
        "unwanted physiological effects of isoflurane and sevoflurane" {
            $quiz.Add((New-Mcq "A common unwanted physiological effect of volatile inhalational anaesthetics is:" @("Dose-dependent cardiorespiratory depression", "Immediate bone growth", "Improved proprioception", "Increased tendon vascularity") 0 "Correct. Isoflurane and sevoflurane commonly cause dose-dependent cardiorespiratory depression."))
            $quiz.Add((New-Mcq "Why must patients on isoflurane or sevoflurane still be closely monitored?" @("Because volatile agents can affect ventilation and blood pressure", "Because they are nutritionally unstable", "Because they cannot produce unconsciousness", "Because they prevent oxygen delivery monitors from working") 0 "Correct. Monitoring is essential because volatile agents can depress ventilation and cardiovascular function."))
            break
        }
        "balanced anaesthesia|anaesthetic triad" {
            $quiz.Add((New-Mcq "Balanced anaesthesia aims to:" @("Use one drug for every anaesthetic effect", "Combine agents so desired effects are achieved with fewer adverse effects", "Avoid analgesia during surgery", "Replace monitoring with lower drug doses") 1 "Correct. Balanced anaesthesia combines agents to achieve hypnosis, analgesia, and muscle relaxation more safely."))
            $quiz.Add((New-Mcq "The anaesthetic triad refers broadly to hypnosis, analgesia, and:" @("Bone healing", "Muscle relaxation", "Immune suppression", "Cartilage mineralisation") 1 "Correct. The anaesthetic triad is commonly described as hypnosis, analgesia, and muscle relaxation."))
            break
        }
        "cartilage" {
            $quiz.Add((New-Mcq "Which cartilage type is the usual articular cartilage in synovial joints?" @("Elastic cartilage", "Hyaline cartilage", "Fibrocartilage", "Calcified cartilage") 1 "Correct. Hyaline cartilage is the standard articular cartilage lining most synovial joints."))
            $quiz.Add((New-Mcq "Why does cartilage heal relatively slowly?" @("It is heavily innervated", "It has poor vascular supply", "It contains osteoclasts", "It mineralises too quickly") 1 "Correct. Limited blood supply is a major reason cartilage has poor healing capacity."))
            break
        }
        "bone|osteoclast|osteoblast|osteocyte|mineralisation|development" {
            $quiz.Add((New-Mcq "Which bone cell is primarily responsible for bone resorption?" @("Osteoblast", "Osteocyte", "Osteoclast", "Chondrocyte") 2 "Correct. Osteoclasts resorb bone during remodelling."))
            $quiz.Add((New-Mcq "An osteocyte is best described as:" @("A bone-forming surface cell", "A mature bone cell embedded in matrix", "A cartilage cell in lacunae", "A precursor of neutrophils") 1 "Correct. Osteocytes are mature bone cells embedded within bone matrix."))
            break
        }
        "three main joint types" {
            $quiz.Add((New-Mcq "Which set correctly lists the three broad joint categories?" @("Fibrous, cartilaginous, synovial", "Elastic, serous, synovial", "Cortical, cancellous, synovial", "Axial, appendicular, visceral") 0 "Correct. Joints are broadly classified as fibrous, cartilaginous, or synovial."))
            $quiz.Add((New-Mcq "Which joint type characteristically has a fluid-filled cavity?" @("Synovial", "Fibrous only", "Primary cartilaginous only", "All joint types equally") 0 "Correct. Synovial joints have a joint cavity containing synovial fluid."))
            break
        }
        "seven classifications of synovial joints" {
            $quiz.Add((New-Mcq "A hinge joint is best characterised by allowing mainly:" @("Rotation around a long axis", "Flexion and extension in one main plane", "No movement at all", "Only gliding with no angular change") 1 "Correct. Hinge joints mainly allow flexion and extension in one plane."))
            $quiz.Add((New-Mcq "Which synovial joint class includes the shoulder?" @("Ball-and-socket", "Pivot", "Plane", "Syndesmosis") 0 "Correct. The shoulder is a classic ball-and-socket synovial joint."))
            break
        }
        "belly, origin, insertion" {
            $quiz.Add((New-Mcq "The origin of a muscle is usually the attachment that is:" @("More fixed during contraction", "Always more distal", "Only on cartilage", "The same as the belly") 0 "Correct. The origin is usually the more fixed attachment."))
            $quiz.Add((New-Mcq "In muscle terminology, the belly refers to the:" @("Fleshy contractile part", "Distal tendon only", "Joint capsule", "Nerve supply") 0 "Correct. The muscle belly is the fleshy contractile part of the muscle."))
            break
        }
        "fracture repair" {
            $quiz.Add((New-Mcq "What is the earliest major event in fracture repair?" @("Osteophyte formation", "Fibrous ankylosis", "Haematoma and inflammation", "Lamellar bone remodelling only") 2 "Correct. Fracture healing begins with haematoma formation and an inflammatory phase."))
            $quiz.Add((New-Mcq "Which phase follows soft callus formation in fracture healing?" @("Bone resorption only", "Hard callus formation", "Cartilage degeneration without replacement", "Immediate return to normal architecture") 1 "Correct. Soft callus is followed by hard callus formation and later remodelling."))
            break
        }
        "synovial joint|carpal joint|shoulder joint|elbow joint|digits" {
            $quiz.Add((New-Mcq "Which of these is a defining feature of a synovial joint?" @("No joint cavity", "Articular cartilage and synovial fluid", "Direct fusion by bone", "Only dense fibrous tissue between bones") 1 "Correct. Synovial joints have a cavity, articular cartilage, and synovial fluid."))
            $quiz.Add((New-Mcq "The main role of synovial fluid is to:" @("Mineralise cartilage", "Increase friction", "Lubricate and support joint nutrition", "Replace ligaments") 2 "Correct. Synovial fluid lubricates the joint and helps nourish articular cartilage."))
            break
        }
        "tendon|ligament" {
            $quiz.Add((New-Mcq "Which structural feature best explains why tendons are strong in tension?" @("Random elastin sheets", "Parallel collagen fibre alignment", "Large synovial cavities", "High osteocyte density") 1 "Correct. Parallel collagen fibres align with tensile loading."))
            $quiz.Add((New-Mcq "Why do tendons often heal slowly?" @("They have no collagen", "They are highly vascular", "They are relatively poorly vascularised", "They contain articular cartilage") 2 "Correct. Limited vascularity slows repair."))
            break
        }
        "skeletal muscle|motor unit|muscle spindle|golgi tendon" {
            $quiz.Add((New-Mcq "A motor unit consists of:" @("One muscle and one tendon", "One motor neuron and the fibres it innervates", "One sensory neuron and one osteocyte", "A ligament plus its blood supply") 1 "Correct. A motor unit is a motor neuron and all the muscle fibres it supplies."))
            $quiz.Add((New-Mcq "Which receptor primarily detects muscle stretch?" @("Golgi tendon organ", "Muscle spindle", "Pacinian corpuscle", "Merkel cell") 1 "Correct. Muscle spindles are stretch receptors within skeletal muscle."))
            break
        }
        "difference between nociception and pain" {
            $quiz.Add((New-Mcq "Which statement best describes nociception?" @("The conscious unpleasant experience only", "The neural processing of noxious stimuli", "A form of bone remodelling", "A synonym for sedation") 1 "Correct. Nociception is the neural processing of noxious stimuli."))
            $quiz.Add((New-Mcq "Pain differs from nociception because pain is:" @("Always absent in animals", "A conscious subjective experience", "Only generated by opioid drugs", "Always identical to tissue injury severity") 1 "Correct. Pain is the conscious subjective experience, not just the neural signal."))
            break
        }
        "nociceptive and neuropathic pain" {
            $quiz.Add((New-Mcq "Nociceptive pain is most directly associated with:" @("Activation of nociceptors by tissue damage or inflammation", "Spontaneous firing from a damaged somatic nerve only", "Absence of any peripheral input", "Purely psychogenic processes") 0 "Correct. Nociceptive pain arises from activation of nociceptors by actual or threatened tissue damage."))
            $quiz.Add((New-Mcq "Neuropathic pain is best described as pain arising from:" @("A lesion or disease of the somatosensory system", "Normal healing in bone", "Healthy synovial fluid pressure", "Muscle hypertrophy alone") 0 "Correct. Neuropathic pain arises from pathology affecting the somatosensory nervous system."))
            break
        }
        "nociception|pain|hyperalgesia|allodynia|analgesia" {
            $quiz.Add((New-Mcq "Which statement best distinguishes nociception from pain?" @("They are always identical", "Nociception is neural encoding; pain is the conscious experience", "Pain is purely spinal and nociception is cortical", "Nociception occurs only in humans") 1 "Correct. Nociception is sensory processing of noxious stimuli, while pain is the subjective experience."))
            $quiz.Add((New-Mcq "Allodynia is best defined as:" @("An exaggerated response to a painful stimulus", "Pain caused by a normally non-painful stimulus", "Complete loss of pain perception", "Pain limited to bone") 1 "Correct. Allodynia is pain caused by a stimulus that is not normally painful."))
            break
        }
        "preventative analgesia" {
            $quiz.Add((New-Mcq "Preventative analgesia aims primarily to:" @("Reduce sensitisation by treating pain before or around the noxious event", "Delay analgesia until severe pain develops", "Replace monitoring during surgery", "Avoid using local anaesthetic techniques") 0 "Correct. Preventative analgesia aims to reduce sensitisation by giving analgesia before or around the painful event."))
            $quiz.Add((New-Mcq "Why can preventative analgesia improve patient comfort?" @("It may reduce central and peripheral sensitisation", "It stops all nociceptor activation permanently", "It eliminates the need for anaesthesia", "It prevents tissue injury") 0 "Correct. It can reduce sensitisation and thereby improve later pain control."))
            break
        }
        "multi-modal analgesia" {
            $quiz.Add((New-Mcq "Multimodal analgesia means:" @("Using one opioid at a very high dose", "Combining analgesic approaches with different mechanisms", "Avoiding local anaesthesia", "Giving analgesics only after surgery") 1 "Correct. Multimodal analgesia combines drugs or techniques with different mechanisms."))
            $quiz.Add((New-Mcq "A key advantage of multimodal analgesia is that it can:" @("Reduce reliance on any one drug and limit dose-related adverse effects", "Guarantee zero pain in every patient", "Replace all monitoring", "Work only in horses") 0 "Correct. By combining mechanisms, multimodal analgesia can reduce reliance on high doses of any single drug."))
            break
        }
        "legal requirements around the keeping and prescribing of opioids" {
            $quiz.Add((New-Mcq "Why are opioids subject to special storage and record-keeping rules?" @("They are controlled drugs", "They are unstable proteins", "They can only be used in rabbits", "They are classed as vaccines") 0 "Correct. Opioids are controlled drugs and are subject to stricter legal requirements."))
            $quiz.Add((New-Mcq "When prescribing opioids, what is especially important in addition to clinical judgement?" @("Accurate legal documentation and secure handling", "Leaving the dose unspecified", "Avoiding written records", "Using only verbal instructions") 0 "Correct. Controlled drugs require careful documentation and secure handling."))
            break
        }
        "recognition and quantification of acute and chronic pain is important" {
            $quiz.Add((New-Mcq "Why is pain scoring useful in veterinary patients?" @("It supports more objective monitoring and treatment decisions", "It replaces the clinical examination", "It is only needed for research", "It eliminates observer variation completely") 0 "Correct. Pain scoring helps make assessment and treatment decisions more systematic."))
            $quiz.Add((New-Mcq "Failure to recognise pain in animals risks:" @("Undertreatment and poorer welfare", "Guaranteed faster healing", "Improved patient behaviour", "Elimination of stress responses") 0 "Correct. Poor pain recognition can lead to undertreatment and worse welfare."))
            break
        }
        "challenges of pain assessment in animals" {
            $quiz.Add((New-Mcq "Why is pain assessment in animals difficult?" @("Animals may mask pain and cannot verbally report it", "Pain cannot occur in animals", "Only imaging can detect pain", "Pain is always obvious if acute") 0 "Correct. Animals cannot describe pain verbally and may hide behavioural signs."))
            $quiz.Add((New-Mcq "Which factor can complicate interpretation of pain-related behaviour?" @("Species differences and stress responses", "Presence of fur only", "Use of normal body temperature", "Having four limbs") 0 "Correct. Species, temperament, and stress can all affect behaviour and complicate assessment."))
            break
        }
        "signs of acute and chronic pain" {
            $quiz.Add((New-Mcq "Which behaviour is commonly consistent with pain in an animal patient?" @("Reluctance to move or altered posture", "Improved appetite in every case", "Guaranteed increased playfulness", "Always normal interaction with examination") 0 "Correct. Reluctance to move and postural change are common pain-associated signs."))
            $quiz.Add((New-Mcq "Compared with acute pain, chronic pain is more likely to present with:" @("Longer-term behavioural and activity changes", "Immediate vocalisation in every patient", "No effect on mobility", "Only changes in coat colour") 0 "Correct. Chronic pain often shows longer-term changes in behaviour, mobility, and activity."))
            break
        }
        "methods of scoring|quantifying pain" {
            $quiz.Add((New-Mcq "A pain scoring system is most useful when it is:" @("Applied consistently over time to the same patient", "Used once and then ignored", "Replaced by guesswork", "Based only on body weight") 0 "Correct. Repeated, consistent use makes pain scoring more useful clinically."))
            $quiz.Add((New-Mcq "Why should a validated species-appropriate pain scale be preferred?" @("Because behaviour and pain expression vary between species", "Because all species show pain identically", "Because only rabbits need scoring", "Because scales replace analgesic plans") 0 "Correct. Pain expression differs by species, so species-appropriate tools are preferable."))
            break
        }
        "licensed opioids" {
            $quiz.Add((New-Mcq "Opioids produce analgesia mainly by acting at:" @("Opioid receptors in the nervous system", "Cyclo-oxygenase enzymes only", "Voltage-gated calcium channels in bone", "Chondrocyte nuclei") 0 "Correct. Opioids mainly act via opioid receptors within the nervous system."))
            $quiz.Add((New-Mcq "A clinically relevant opioid adverse effect can include:" @("Sedation and respiratory depression", "Immediate bone mineralisation", "Enhanced tendon repair", "Permanent local anaesthesia") 0 "Correct. Sedation and respiratory depression are recognised opioid effects."))
            break
        }
        "opioid" {
            $quiz.Add((New-Mcq "Opioids are used clinically mainly because they provide:" @("Bone mineralisation", "Analgesia", "Cartilage regeneration", "Antibacterial action") 1 "Correct. Opioids are primarily used for analgesia."))
            $quiz.Add((New-Mcq "Why is opioid prescribing subject to stricter control?" @("They are always inhaled agents", "They are controlled drugs with legal handling requirements", "They replace NSAIDs completely", "They are only used in horses") 1 "Correct. Opioids are controlled drugs and require careful legal record-keeping and prescribing."))
            break
        }
        "NSAID" {
            $quiz.Add((New-Mcq "NSAIDs mainly reduce pain and inflammation by inhibiting:" @("Voltage-gated sodium channels", "Cyclo-oxygenase pathways", "Acetylcholinesterase", "Calcium release from the sarcoplasmic reticulum") 1 "Correct. NSAIDs act mainly through COX inhibition."))
            $quiz.Add((New-Mcq "Why should owners be given clear NSAID instructions?" @("Because NSAIDs have no adverse effects", "Because safe dosing and monitoring matter", "Because they can replace all anaesthetic drugs", "Because they are nutritionally essential") 1 "Correct. Owner guidance matters because dose, duration, and adverse-effect monitoring are important."))
            break
        }
        "local anaesthetic" {
            $quiz.Add((New-Mcq "Local anaesthetics mainly prevent nerve conduction by blocking:" @("Sodium channels", "Histamine receptors", "Muscle spindles", "Osteoclast pumps") 0 "Correct. Local anaesthetics primarily block voltage-gated sodium channels."))
            $quiz.Add((New-Mcq "The main clinical value of a local anaesthetic technique is to:" @("Increase nociception", "Provide targeted loss of sensation", "Mineralise bone", "Stimulate tendon healing") 1 "Correct. Local anaesthetics provide targeted sensory blockade."))
            break
        }
        "key pharmacology of other commonly used analgesics|other commonly used analgesics|different drugs used to treat chronic pain|evidence of efficacy" {
            $quiz.Add((New-Mcq "When comparing chronic pain drugs, why is evidence quality important?" @("Different drugs have different levels of support for efficacy", "All chronic pain drugs work equally well in every species", "Mechanism never matters", "Owner compliance has no impact") 0 "Correct. Evidence strength differs between drug classes and indications."))
            $quiz.Add((New-Mcq "A rational chronic pain plan is usually based on:" @("Evidence, patient response, and adverse-effect profile", "Only drug colour", "Only whether the drug is injectable", "Ignoring species differences") 0 "Correct. Rational drug choice considers evidence, patient response, and adverse effects."))
            break
        }
        "inhalational|injectable anaesthetic" {
            $quiz.Add((New-Mcq "Minimum Alveolar Concentration (MAC) is used as an index of:" @("Analgesic duration only", "Inhalational anaesthetic potency", "Renal blood flow", "Suture strength") 1 "Correct. MAC is a standard measure of inhalational anaesthetic potency."))
            $quiz.Add((New-Mcq "Which statement best fits balanced anaesthesia?" @("Use one drug to maximise every effect", "Combine agents to achieve hypnosis, analgesia, and muscle relaxation more safely", "Avoid monitoring during anaesthesia", "Use only inhalational induction") 1 "Correct. Balanced anaesthesia combines agents so no single drug must do everything at a high dose."))
            break
        }
        "forelimb|scapula|humerus|shoulder|elbow|brachium|antebrachium|carpal|brachial nerve plexus" {
            $quiz.Add((New-Mcq "The brachial plexus primarily supplies nerves to the:" @("Thoracic organs", "Forelimb", "Abdominal wall only", "Pelvic limb") 1 "Correct. The brachial plexus supplies the forelimb."))
            $quiz.Add((New-Mcq "Which statement best fits extrinsic forelimb muscles?" @("They attach the limb to the trunk", "They only move the digits", "They are found only in birds", "They form synovial fluid") 0 "Correct. Extrinsic muscles connect the limb to the trunk and help position the limb."))
            break
        }
        "terms involved in movement|flexion, extension, adduction" {
            $quiz.Add((New-Mcq "Flexion usually describes movement that:" @("Decreases the angle at a joint", "Increases the angle at every joint", "Means rotation around the long axis only", "Always moves the limb away from the midline") 0 "Correct. Flexion usually decreases the angle between articulating segments."))
            $quiz.Add((New-Mcq "Adduction refers to movement:" @("Towards the midline", "Away from the midline", "Only in a cranial direction", "Only at synovial hinge joints") 0 "Correct. Adduction is movement towards the midline."))
            break
        }
        "flexor surfaces of the forelimb and hindlimb" {
            $quiz.Add((New-Mcq "Why is the flexor surface not oriented the same way in every limb segment?" @("Embryological rotation changes the orientation between forelimb and hindlimb", "Because flexors are absent in the hindlimb", "Because only the forelimb has joints", "Because extension is impossible in the hindlimb") 0 "Correct. Limb development and rotation affect how flexor surfaces are oriented."))
            $quiz.Add((New-Mcq "When comparing forelimb and hindlimb, correct use of flexor surface terminology depends on:" @("Understanding limb orientation and joint anatomy", "Ignoring anatomical position", "Only memorising species names", "Assuming all surfaces match exactly") 0 "Correct. Correct comparison depends on anatomical orientation and joint arrangement."))
            break
        }
        "compare the gross anatomy of the forelimb across the common domestic species" {
            $quiz.Add((New-Mcq "Why is species comparison important in forelimb anatomy?" @("Dogs, horses, and cattle differ in specialisation and weight-bearing design", "All domestic species have identical forelimbs", "Only horses possess a scapula", "Species comparison is not clinically relevant") 0 "Correct. Species differences reflect functional adaptation and matter clinically."))
            $quiz.Add((New-Mcq "Which species is most adapted for a single functional weight-bearing digit in the forelimb?" @("Horse", "Dog", "Cat", "Rabbit") 0 "Correct. The horse forelimb is highly adapted for single-digit weight-bearing."))
            break
        }
        "bones and bony prominences of the forelimb|bony prominences of the forelimb" {
            $quiz.Add((New-Mcq "Why are bony prominences important clinically?" @("They serve as landmarks for palpation, muscle attachment, and imaging interpretation", "They only matter in birds", "They replace soft tissue landmarks entirely", "They are unrelated to orthopaedics") 0 "Correct. Bony prominences are important anatomical and clinical landmarks."))
            $quiz.Add((New-Mcq "Which of these is a forelimb bone rather than a muscle?" @("Scapula", "Triceps brachii", "Biceps brachii", "Extensor carpi radialis") 0 "Correct. The scapula is a bone of the forelimb."))
            break
        }
        "term extrinsic|extrinsic muscles of the forelimb" {
            $quiz.Add((New-Mcq "Extrinsic forelimb muscles are defined mainly by attaching the limb to the:" @("Trunk", "Digits only", "Pelvis", "Tail") 0 "Correct. Extrinsic muscles connect the forelimb to the trunk."))
            $quiz.Add((New-Mcq "Which statement best describes the function of extrinsic forelimb muscles?" @("They position and support the limb relative to the trunk", "They only move the carpus", "They are sensory structures", "They form synovial fluid") 0 "Correct. Extrinsic muscles help support and move the limb relative to the trunk."))
            break
        }
        "forelimb is attached to the trunk" {
            $quiz.Add((New-Mcq "The mammalian forelimb is attached to the trunk mainly by:" @("Muscles rather than a bony clavicular articulation in many domestic species", "A large synovial joint with the sternum", "Fibrocartilage alone", "A direct humerus-rib articulation") 0 "Correct. In many domestic species the forelimb is attached largely by muscles, forming a synsarcosis."))
            $quiz.Add((New-Mcq "Why is this muscular attachment arrangement clinically important?" @("It contributes to shock absorption and limb mobility", "It prevents any forelimb movement", "It makes nerves unnecessary", "It means the scapula cannot move") 0 "Correct. Muscular suspension helps absorb shock and allows scapular movement."))
            break
        }
        "stability of the shoulder joint" {
            $quiz.Add((New-Mcq "A major contributor to shoulder stability in the dog is:" @("Muscles and tendons around the joint", "A very deep bony socket alone", "An interosseous membrane", "Complete fusion of the joint capsule") 0 "Correct. Shoulder stability relies heavily on surrounding muscles and tendons."))
            $quiz.Add((New-Mcq "Compared with the elbow, the shoulder generally has:" @("More mobility and less bony constraint", "No capsule", "No supporting soft tissues", "Only hinge movement") 0 "Correct. The shoulder is relatively mobile and less constrained by bony congruity than the elbow."))
            break
        }
        "joint capsule and range of movement of the shoulder joint" {
            $quiz.Add((New-Mcq "The shoulder joint capsule must allow enough laxity to permit:" @("A useful range of motion", "No movement at all", "Only axial rotation of the trunk", "Permanent joint fusion") 0 "Correct. The capsule permits movement while still helping contain and support the joint."))
            $quiz.Add((New-Mcq "Which movement is strongly associated with the shoulder joint?" @("Flexion and extension", "Only pronation and supination", "No angular movement", "Only pelvic rotation") 0 "Correct. The shoulder primarily permits flexion and extension, with some additional movement."))
            break
        }
        "carpal canal" {
            $quiz.Add((New-Mcq "The carpal canal is clinically important because it transmits:" @("Structures such as tendons and neurovascular elements across the carpus", "Only synovial fluid", "Only bone marrow", "Only articular cartilage") 0 "Correct. The carpal canal conveys important structures across the carpal region."))
            $quiz.Add((New-Mcq "A canal or tunnel in limb anatomy is significant mainly because it:" @("Constrains and protects structures passing through it", "Prevents any tendon movement", "Contains cortical bone only", "Replaces the need for ligaments") 0 "Correct. These tunnels help protect and guide important structures."))
            break
        }
        "brachial nerve plexus" {
            $quiz.Add((New-Mcq "The brachial plexus is formed from which type of nerves?" @("Ventral branches of spinal nerves", "Dorsal roots only", "Cranial nerves only", "Autonomic ganglia only") 0 "Correct. The brachial plexus is formed from ventral branches of spinal nerves."))
            $quiz.Add((New-Mcq "The main clinical relevance of the brachial plexus is that it supplies much of the:" @("Forelimb motor and sensory innervation", "Pelvic canal", "Tail musculature only", "Thoracic viscera only") 0 "Correct. The brachial plexus is central to forelimb motor and sensory supply."))
            break
        }
        "course and distribution of the main nerves in the forelimb|sensory innervation of the forelimb" {
            $quiz.Add((New-Mcq "Why is knowledge of forelimb nerve distribution clinically important?" @("It helps localise neurological lesions", "It removes the need for orthopaedic examination", "It is only relevant in cattle", "It prevents all traumatic injury") 0 "Correct. Nerve distribution helps localise lesions and interpret deficits."))
            $quiz.Add((New-Mcq "Sensory innervation maps are useful because they help predict:" @("Areas of altered sensation after nerve injury", "Bone density only", "Joint capsule thickness only", "Ligament length only") 0 "Correct. Knowing sensory territories helps identify the likely nerve affected."))
            break
        }
        "identify the main bony prominences of the forelimb of the canine, equine and bovine species on bone specimens|radiographic interpretation" {
            $quiz.Add((New-Mcq "Why are palpable or visible bony prominences useful in radiology?" @("They act as anatomical landmarks for orientation and interpretation", "They replace the need for correct positioning", "They are not visible radiographically", "They occur only in the dog") 0 "Correct. Bony prominences are important landmarks for orienting and interpreting radiographs."))
            $quiz.Add((New-Mcq "Applying osteological knowledge to radiographs mainly helps you:" @("Identify normal landmarks and recognise abnormal position or morphology", "Avoid using anatomical terms", "Replace all other imaging modalities", "Determine drug metabolism") 0 "Correct. Anatomical knowledge helps identify landmarks and abnormalities on radiographs."))
            break
        }
        "identify the extrinsic muscles of the forelimb on a cadaver|intrinsic muscles of the shoulder and brachium on a cadaver|intrinsic muscles of the antebrachium on a cadaver" {
            $quiz.Add((New-Mcq "In a cadaver practical, the main revision goal is to recognise muscles by:" @("Their position, attachments, and relationships to neighbouring structures", "Their blood group", "Their RNA sequence", "Their MAC value") 0 "Correct. Practical identification depends on location, attachments, and relations."))
            $quiz.Add((New-Mcq "Why is cadaveric identification valuable?" @("It links three-dimensional anatomy to clinical examination and surgery", "It replaces all theoretical anatomy", "It is only useful for naming bones", "It eliminates species variation") 0 "Correct. Cadaver work reinforces clinically useful three-dimensional anatomy."))
            break
        }
        "origin, insertion, and action of the extrinsic muscles of the forelimb|origin, insertion, action, and innervation of the intrinsic muscles of the shoulder and brachium|origin, insertion, action, and innervation of the intrinsic muscles of the antebrachium" {
            $quiz.Add((New-Mcq "When revising a muscle, which combination is most useful clinically?" @("Origin, insertion, action, and innervation", "Colour, smell, and weight only", "Species name and patient age only", "Joint fluid type only") 0 "Correct. Muscle revision is strongest when you know its attachments, action, and innervation."))
            $quiz.Add((New-Mcq "Knowing a muscle's innervation helps you predict:" @("The effects of nerve injury on function", "Its bone mineral density", "The patient's body temperature", "Cartilage nutrition") 0 "Correct. Innervation is key for predicting deficits after nerve injury."))
            break
        }
        "demonstrate the extrinsic muscles|demonstrate antebrachial intrinsic muscles|across the common domestic species" {
            $quiz.Add((New-Mcq "When comparing muscles across species, what must be remembered?" @("Their arrangement can vary with species function and locomotion", "All species have identical muscular patterns", "Only bones vary between species", "Innervation never changes") 0 "Correct. Species differences reflect adaptation and must be recognised."))
            $quiz.Add((New-Mcq "Demonstrating structures across species is useful because it improves:" @("Transfer of anatomy knowledge between species and clinical contexts", "Only handwriting speed", "Only radiographic exposure time", "Only legal documentation") 0 "Correct. Cross-species demonstration strengthens comparative anatomical understanding."))
            break
        }
        "lateral elbow radiograph identify|craniocaudal elbow radiograph identify" {
            $quiz.Add((New-Mcq "Why does correct radiographic positioning matter when identifying elbow structures?" @("Superimposition and projection affect what can be recognised", "Positioning does not affect image interpretation", "Only CT needs positioning", "Bone landmarks disappear if the patient is sedated") 0 "Correct. Projection and superimposition strongly affect radiographic interpretation."))
            $quiz.Add((New-Mcq "A named process or epicondyle on an elbow radiograph is best thought of as:" @("An anatomical landmark used for orientation and diagnosis", "A type of synovial fluid", "A drug side effect", "A muscle only visible on CT") 0 "Correct. These are anatomical landmarks used to orient and interpret the image."))
            break
        }
        "positioning for craniocaudal, flexed mediolateral and mediolateral elbow radiographs" {
            $quiz.Add((New-Mcq "Why is standardised elbow positioning important during radiography?" @("It improves reproducibility and landmark interpretation", "It eliminates all radiation exposure", "It prevents the need for orthopaedic knowledge", "It makes sedation impossible") 0 "Correct. Standard positioning improves reproducibility and interpretation."))
            $quiz.Add((New-Mcq "Using more than one orthogonal view is important because it:" @("Reduces the risk of missing lesions hidden by superimposition", "Guarantees CT-quality detail", "Replaces positioning aids", "Makes exposure factors irrelevant") 0 "Correct. Orthogonal views reduce the chance of missing lesions because of superimposition."))
            break
        }
        "radiograph|radiology|computed tomography|\bCT\b|sclerosis|fissure" {
            $quiz.Add((New-Mcq "Compared with plain radiography, CT is especially useful because it:" @("Cannot image bone", "Provides cross-sectional detail with less superimposition", "Uses no radiation", "Always replaces the clinical exam") 1 "Correct. CT provides cross-sectional imaging and reduces superimposition of structures."))
            $quiz.Add((New-Mcq "In musculoskeletal imaging, sclerosis usually means:" @("Decreased opacity", "Increased opacity or bone density", "Gas within the joint", "Loss of all cortical margins") 1 "Correct. Sclerosis refers to increased radiopacity or density."))
            break
        }
        "osteochondritis dissecans|developmental elbow diseases|elbow dysplasia|developmental orthopaedic disease|screening schemes for orthopaedic disease|ethical implications of breeding" {
            $quiz.Add((New-Mcq "Why is developmental orthopaedic disease considered multifactorial?" @("Genetics, growth, nutrition, and biomechanics can all contribute", "It is caused by one identical mutation in every case", "It is unrelated to growth", "It affects only adult skin") 0 "Correct. Developmental orthopaedic disease is influenced by multiple interacting factors."))
            $quiz.Add((New-Mcq "Why are screening schemes relevant in inherited or developmental orthopaedic disease?" @("They support risk assessment and breeding decisions", "They replace all clinical examination", "They are only for human medicine", "They guarantee elimination of disease") 0 "Correct. Screening schemes help assess risk and inform breeding choices."))
            break
        }
        "effects of inflammation locally within a joint" {
            $quiz.Add((New-Mcq "Inflammation within a joint commonly leads to pain because inflammatory mediators:" @("Sensitise tissues and alter joint function", "Immediately regenerate cartilage", "Eliminate synovial fluid", "Fuse the joint capsule instantly") 0 "Correct. Inflammatory mediators sensitise tissues and contribute to pain and dysfunction."))
            $quiz.Add((New-Mcq "A likely local consequence of joint inflammation is:" @("Effusion and altered synovial environment", "Improved range of motion in every case", "Immediate bone fusion", "Loss of all ligamentous support") 0 "Correct. Joint inflammation often alters synovial fluid and can cause effusion."))
            break
        }
        "pain can influence an animals behaviour during an examination" {
            $quiz.Add((New-Mcq "A painful patient may behave differently during examination because pain can cause:" @("Guarding, anxiety, or reduced cooperation", "Guaranteed relaxation", "Immediate increased appetite", "Uniform responses in all species") 0 "Correct. Pain can change behaviour, guarding, and willingness to be examined."))
            $quiz.Add((New-Mcq "How should awareness of pain alter clinical examination?" @("Handle gently and interpret findings in the context of pain-related behaviour", "Ignore behaviour if the animal is quiet", "Avoid analgesia until after the exam", "Assume all aggression is non-pain related") 0 "Correct. Examination should account for pain and be adapted appropriately."))
            break
        }
        "synovial fluid|effusion|osteophyte" {
            $quiz.Add((New-Mcq "What is the main normal role of synovial fluid?" @("Lubrication and support of cartilage nutrition", "Bone mineralisation", "Muscle contraction", "Oxygen transport") 0 "Correct. Synovial fluid lubricates the joint and helps support cartilage nutrition."))
            $quiz.Add((New-Mcq "An osteophyte is best described as:" @("A bony outgrowth associated with joint change", "A normal synovial cell", "A tendon sheath", "A local anaesthetic complication") 0 "Correct. Osteophytes are bony outgrowths associated with joint pathology."))
            break
        }
        "gross and cytological appearance of normal synovial fluid|inflamed joint" {
            $quiz.Add((New-Mcq "Compared with normal synovial fluid, inflamed synovial fluid is more likely to show:" @("Increased cellularity and altered appearance", "No change at all", "Immediate bone fragments in every sample", "Always black pigmentation") 0 "Correct. Inflammation commonly changes both the gross and cytological appearance of synovial fluid."))
            $quiz.Add((New-Mcq "Cytology of synovial fluid is useful because it helps assess:" @("Inflammatory cell populations and joint pathology", "Only bone length", "Only ligament tensile strength", "Only anaesthetic risk") 0 "Correct. Synovial fluid cytology helps assess inflammation and other joint pathology."))
            break
        }
        "computed tomography \(CT\) compared to radiography|clinical indications for CT and radiography" {
            $quiz.Add((New-Mcq "A major advantage of CT over radiography in elbow dysplasia work-up is:" @("Reduced superimposition and better cross-sectional detail", "No ionising radiation", "No need for positioning", "It always replaces radiography") 0 "Correct. CT reduces superimposition and gives cross-sectional detail."))
            $quiz.Add((New-Mcq "Why might radiography still be used even when CT is available?" @("It remains useful, accessible, and appropriate for some initial assessments", "Because CT cannot image bone", "Because radiography always gives more detail", "Because CT can never assess joints") 0 "Correct. Radiography still has useful clinical indications despite CT advantages."))
            break
        }
        "sclerosis.*fissure lines" {
            $quiz.Add((New-Mcq "On CT, sclerosis means:" @("Increased bone opacity or density", "Gas within bone", "Loss of all mineral content", "A tendon tear") 0 "Correct. Sclerosis refers to increased density or opacity."))
            $quiz.Add((New-Mcq "A fissure line on CT generally suggests:" @("A linear defect or abnormal line within bone", "Normal synovial fluid layering", "A muscle spindle", "A type of anaesthetic machine fault") 0 "Correct. A fissure line refers to a linear abnormality within bone."))
            break
        }
        "informed consent|prescription|legislation" {
            $quiz.Add((New-Mcq "Informed consent before a procedure requires the owner to receive:" @("No explanation if the case is routine", "Enough information to understand risks, benefits, and alternatives", "Only the cost estimate", "Only the animal's weight") 1 "Correct. Informed consent requires adequate information about the procedure and its implications."))
            $quiz.Add((New-Mcq "A valid veterinary prescription should include:" @("Only the drug name", "Key patient, prescriber, and dosing details", "Only the owner's surname", "Only a practice stamp") 1 "Correct. Prescriptions need appropriate identifying and dosing information."))
            break
        }
        "charge for writing a prescription" {
            $quiz.Add((New-Mcq "Why might a veterinary practice charge for writing a prescription?" @("Because the process involves professional time, legal responsibility, and administration", "Because prescriptions are never clinically necessary", "Because written records are optional", "Because prescriptions automatically include the drug cost") 0 "Correct. A prescription reflects professional time, responsibility, and administrative work."))
            $quiz.Add((New-Mcq "A prescription is not simply a label because it also represents:" @("A professional and legal document", "A type of radiograph", "A cartilage sample", "A form of local anaesthesia") 0 "Correct. Prescriptions are professional and legal documents."))
            break
        }
        "aseptic|surgery|wound|sutures" {
            $quiz.Add((New-Mcq "Why is strict aseptic technique important in surgery?" @("To increase inflammation", "To reduce contamination and surgical infection risk", "To shorten bone length", "To eliminate the need for consent") 1 "Correct. Asepsis minimises contamination and infection risk."))
            $quiz.Add((New-Mcq "Skin sutures are removed based mainly on:" @("The moon phase", "Expected tissue healing time and the tissue involved", "How expensive the procedure was", "Whether the animal is male or female") 1 "Correct. Removal timing depends on tissue healing and species-specific considerations."))
            break
        }
        "define terms associated with anaesthesia" {
            $quiz.Add((New-Mcq "Which term refers specifically to loss of sensation in a limited area without necessarily causing unconsciousness?" @("Local anaesthesia", "Premedication", "Euthanasia", "General anaesthesia") 0 "Correct. Local anaesthesia refers to loss of sensation in a limited area."))
            $quiz.Add((New-Mcq "Analgesia is best defined as:" @("Relief or reduction of pain", "Loss of consciousness", "Muscle hypertrophy", "An inflammatory reaction") 0 "Correct. Analgesia means relief or reduction of pain."))
            break
        }
        "sequence of events during general anaesthesia|induction .* maintenance" {
            $quiz.Add((New-Mcq "Induction of general anaesthesia is the stage where the patient:" @("Transitions from conscious to anaesthetised", "Recovers to full wakefulness", "Develops a fracture callus", "Undergoes skin healing") 0 "Correct. Induction is the transition into general anaesthesia."))
            $quiz.Add((New-Mcq "Which pairing is correct?" @("Induction: getting the patient under anaesthesia; maintenance: keeping them under anaesthesia", "Induction: recovery; maintenance: premedication", "Induction: local block only; maintenance: euthanasia only", "Induction and maintenance always use the same route") 0 "Correct. Induction initiates anaesthesia and maintenance keeps it at the required depth."))
            break
        }
        "anaesthetic risk|epidemiological studies" {
            $quiz.Add((New-Mcq "Why do species and breed matter when assessing anaesthetic risk?" @("They can influence physiology, airway anatomy, and response to drugs", "They only matter for coat colour", "They never affect anaesthetic management", "They are relevant only to orthopaedics") 0 "Correct. Species and breed can influence airway, physiology, and drug responses."))
            $quiz.Add((New-Mcq "What is the value of epidemiological studies in anaesthesia?" @("They help identify risk patterns and improve practice", "They replace all clinical judgement", "They are unrelated to patient safety", "They are used only for radiography") 0 "Correct. Epidemiological studies inform risk assessment and safer practice."))
            break
        }
        "legislation associated with anaesthesia|up to date guidance" {
            $quiz.Add((New-Mcq "Why must anaesthesia practice be linked to current guidance as well as core principles?" @("Legal and professional guidance can change over time", "Guidance is never updated", "Legislation matters only for imaging", "Drug use is unaffected by regulation") 0 "Correct. Legal and professional guidance can change, so practice must stay current."))
            $quiz.Add((New-Mcq "A safe professional approach to anaesthesia legislation is to:" @("Know where to check current official guidance", "Rely only on memory from one lecture", "Ignore documentation requirements", "Avoid checking updates") 0 "Correct. Clinicians should know where to find up-to-date official guidance."))
            break
        }
        "sacroiliac joint|hip joint|stifle joint|tarsal joint|hindlimb|lumbosacral plexus|blood vessels" {
            $quiz.Add((New-Mcq "Why are the joints and neurovascular structures of the hindlimb clinically important?" @("They determine movement, stability, neurological function, and access for examination or procedures", "They only matter during radiography", "They are unrelated to locomotion", "They replace the need for muscle anatomy") 0 "Correct. Hindlimb joints, nerves, and vessels are central to locomotion, neurological assessment, and clinical procedures."))
            $quiz.Add((New-Mcq "Knowledge of hindlimb neurovascular anatomy is directly useful for tasks such as:" @("Pulse palpation, blood sampling, and localising nerve injury", "Only writing prescriptions", "Only interpreting skin wounds", "Avoiding all physical examination") 0 "Correct. Hindlimb anatomy supports procedures and lesion localisation."))
            break
        }
        "Roentgen signs|ultrasound image" {
            $quiz.Add((New-Mcq "Why are named radiographic signs useful?" @("They provide a consistent framework for describing abnormalities", "They replace anatomy knowledge", "They are only relevant in CT", "They eliminate the need for image quality assessment") 0 "Correct. Standardised radiographic signs help describe and interpret abnormalities consistently."))
            $quiz.Add((New-Mcq "Using appropriate terminology in ultrasound interpretation is important because it:" @("Improves clarity and consistency in image description", "Changes the physics of the image", "Eliminates operator dependence", "Replaces the need for scanning technique") 0 "Correct. Correct terminology improves communication and interpretation."))
            break
        }
        "pre-anaesthetic assessment|ASA Classification|pre-operative fasting|safety checklists|ancillary diagnostic tests" {
            $quiz.Add((New-Mcq "What is a key purpose of pre-anaesthetic assessment?" @("To identify risk factors and guide the anaesthetic plan", "To avoid examining the patient", "To replace intraoperative monitoring", "To determine bone density") 0 "Correct. Pre-anaesthetic assessment identifies risk and helps shape the plan."))
            $quiz.Add((New-Mcq "Why are safety checklists valuable before anaesthesia?" @("They reduce avoidable errors and improve patient safety", "They remove the need for communication", "They are only useful in human hospitals", "They replace fasting protocols") 0 "Correct. Checklists reduce avoidable omissions and improve safety."))
            break
        }
        "aims of premedication|premedication before general anaesthesia|routes of administration of drugs for premedication and sedation|marketing authorisation for administration to dogs, cats and rabbits|drugs used for premedication and sedation|premedication and sedation protocols|premedicated patient|sedated patient" {
            $quiz.Add((New-Mcq "A major aim of premedication before general anaesthesia is to:" @("Reduce stress and support smoother induction and peri-anaesthetic management", "Replace all monitoring", "Prevent the need for any induction agent", "Cause immediate recovery") 0 "Correct. Premedication helps reduce stress and can improve induction and peri-anaesthetic management."))
            $quiz.Add((New-Mcq "When choosing a premedication or sedation protocol, an important principle is to match the drugs to the:" @("Patient, procedure, and clinical scenario", "Colour of the syringe only", "Radiographic exposure time", "Owner preference alone") 0 "Correct. Drug choice should be tailored to the patient, procedure, and clinical context."))
            break
        }
        "diagnostic quality of a radiographic image|technical quality of a radiographic image|safety hazards associated with the acquisition of radiographic images" {
            $quiz.Add((New-Mcq "A radiograph is of diagnostic quality only if it has:" @("Adequate positioning, exposure, and collimation for interpretation", "Any exposure settings as long as the patient is visible", "No need for anatomical coverage", "No need for radiation safety") 0 "Correct. Diagnostic quality depends on appropriate positioning, exposure, and image quality."))
            $quiz.Add((New-Mcq "A key safety principle during radiograph acquisition is to:" @("Minimise unnecessary exposure to ionising radiation", "Ignore positioning aids", "Stand as close as possible without protection", "Repeat images without reviewing quality") 0 "Correct. Radiation exposure should be minimised using good safety practice."))
            break
        }
        "assess a wound|principles of cleaning, debridement, closure|excess granulation tissue|medications, dressings and bandages|goals of managing wounds|wound management" {
            $quiz.Add((New-Mcq "The first step in wound management is usually to:" @("Assess the wound and the patient systematically", "Bandage immediately without examination", "Always close the wound at once", "Ignore contamination level") 0 "Correct. Wound management starts with proper assessment of the wound and the patient."))
            $quiz.Add((New-Mcq "Debridement is performed mainly to:" @("Remove devitalised or contaminated tissue and support healing", "Increase contamination", "Replace the need for bandaging", "Prevent all granulation tissue from forming") 0 "Correct. Debridement removes non-viable tissue and supports progression to healthier healing."))
            break
        }
        "define asepsis|achieving asepsis|patient preparation|surgeon preparation|surgical instruments|operating theatre protocol|prophylactic antimicrobials|SSIs" {
            $quiz.Add((New-Mcq "Asepsis is best defined as:" @("Prevention or minimisation of contamination by microorganisms", "Complete absence of oxygen", "Use of analgesics before surgery", "Only sterilising the surgeon's gloves") 0 "Correct. Asepsis concerns preventing contamination by microorganisms."))
            $quiz.Add((New-Mcq "Why are patient preparation, surgeon preparation, sterile instruments, and theatre protocol all important?" @("Asepsis depends on multiple linked steps rather than one single measure", "Because one of them alone is always sufficient", "Because antibiotics replace them", "Because they only matter in orthopaedics") 0 "Correct. Asepsis is achieved through a chain of coordinated measures."))
            break
        }
        "health and safety|RIDDOR|COSHH|Electricity|Pressurized gas systems|Anaesthetic gases|Manual handling|Ionising radiation|cat bite|injuries sustained by people due to animals|hazards associated with the items below" {
            $quiz.Add((New-Mcq "Why is formal health and safety knowledge important in veterinary practice?" @("Staff face real occupational risks from animals, equipment, drugs, and the environment", "It is only relevant for administrative staff", "It replaces clinical training", "It applies only when surgery is performed") 0 "Correct. Veterinary practice involves significant occupational hazards that require active risk management."))
            $quiz.Add((New-Mcq "Which principle best fits good health and safety practice?" @("Recognise hazards, assess risk, and take proportionate steps to reduce harm", "Ignore low-frequency risks entirely", "Assume equipment is safe if it looks clean", "Use written protocols only after an incident") 0 "Correct. Good safety practice starts with hazard recognition, risk assessment, and control measures."))
            break
        }
        "muscle atrophy|sedation in small animal practice|protocols for sedation|sedatives on a patient|clinical care of the sedated dog" {
            $quiz.Add((New-Mcq "Disuse muscle atrophy differs from neurogenic atrophy because neurogenic atrophy is driven primarily by:" @("Loss of nerve supply", "Reduced appetite only", "Joint lubrication", "Improved exercise tolerance") 0 "Correct. Neurogenic atrophy follows denervation, whereas disuse atrophy follows reduced use."))
            $quiz.Add((New-Mcq "A key principle of sedation is that the patient still requires:" @("Appropriate monitoring and supportive care", "No observation once sedated", "Only radiography", "No assessment of physiological effects") 0 "Correct. Sedated patients still require monitoring and careful clinical care."))
            break
        }
        "bacteriostatic and bactericidal|time- and concentration-dependent bactericidal|spectrum of activity|beta-lactam|penicillins and cephalosporins|clavulanic acid|BSAVA guidelines for responsible antibiotic use" {
            $quiz.Add((New-Mcq "Bactericidal drugs are intended primarily to:" @("Kill bacteria", "Only slow bacterial growth", "Block all inflammation", "Provide analgesia") 0 "Correct. Bactericidal drugs kill bacteria, whereas bacteriostatic drugs mainly inhibit growth."))
            $quiz.Add((New-Mcq "Why are amoxicillin and clavulanic acid often combined?" @("Clavulanic acid helps protect amoxicillin from some beta-lactamases", "They have identical mechanisms and no resistance relevance", "Clavulanic acid is a sedative", "The combination avoids the need for dosing") 0 "Correct. Clavulanic acid can inhibit some beta-lactamases and help preserve amoxicillin activity."))
            break
        }
        "non-pharmacological strategies.*osteoarthritis|tramadol|paracetamol|gabapentin|nerve growth factor|quality of life" {
            $quiz.Add((New-Mcq "A sensible osteoarthritis plan usually includes more than drugs because:" @("Weight control, exercise planning, and environmental modification can also improve outcome", "Osteoarthritis never causes chronic pain", "Non-pharmacological care is only relevant in horses", "Drug therapy should never be combined with anything else") 0 "Correct. OA management is often multimodal and includes non-pharmacological strategies."))
            $quiz.Add((New-Mcq "Why are quality-of-life assessment tools useful in chronic disease?" @("They help owners and clinicians monitor the patient's functional welfare over time", "They replace all clinical judgement", "They are only used after euthanasia", "They are limited to radiography cases") 0 "Correct. Quality-of-life tools support structured assessment over time."))
            break
        }
        "Hindlimb 1 practical|Hindlimb 2 practical|muscles of the hip and thigh|muscles of the crus|hip and thigh muscles" {
            $quiz.Add((New-Mcq "In hindlimb practical anatomy, knowing origin, insertion, action, and innervation helps most with:" @("Linking structure to function and predicting effects of nerve injury", "Replacing the need to identify muscles visually", "Determining MAC", "Estimating synovial fluid volume") 0 "Correct. OIAI knowledge links muscle anatomy to function and clinical deficits."))
            $quiz.Add((New-Mcq "Why is cadaveric revision of hip, thigh, and crus muscles useful?" @("It reinforces three-dimensional relationships relevant to examination and surgery", "It removes the need for species comparison", "It is relevant only to radiologists", "It prevents all locomotor disease") 0 "Correct. Practical anatomy strengthens understanding of clinically relevant three-dimensional relationships."))
            break
        }
        "Diagnostic Cytology|cytological specimens|cytological samples|cytological preparations|staining procedures used in cytological examinations|cytological evaluation of samples|cytological evidence of inflammation" {
            $quiz.Add((New-Mcq "A major advantage of cytology in clinical practice is that it often provides:" @("Rapid, minimally invasive cellular assessment", "A full tissue architecture assessment every time", "Culture results within seconds", "No need for sample preparation") 0 "Correct. Cytology is often rapid and minimally invasive, but it does not give the same architectural detail as histopathology."))
            $quiz.Add((New-Mcq "Which finding would be most consistent with a poor-quality cytology preparation rather than true pathology?" @("Marked smear artefact obscuring cellular detail", "A mixed inflammatory cell population", "Intracellular bacteria in neutrophils", "A monomorphic neoplastic population") 0 "Correct. Artefact can obscure interpretation and must be distinguished from genuine pathology."))
            break
        }
        "Haematology: Approach to Anaemia and bleeding disorders - Part A|regenerative anaemia|non-regenerative anaemia|bleeding disorders|RBC abnormalities" {
            $quiz.Add((New-Mcq "Which feature best supports a diagnosis of regenerative anaemia?" @("Evidence of an appropriate bone marrow response with increased immature erythrocytes", "Persistent absence of reticulocytes despite blood loss", "A leukopenia pattern only", "Normal red cell parameters in every case") 0 "Correct. Regenerative anaemia is characterised by an appropriate erythroid response, often detected as reticulocytosis in species where this is assessed."))
            $quiz.Add((New-Mcq "Why is it important to distinguish anaemia from a bleeding disorder clinically?" @("The differential diagnoses and diagnostic plan are not the same", "Both are managed identically in all species", "Bleeding disorders never cause anaemia", "Anaemia always proves a platelet disorder") 0 "Correct. Anaemia and bleeding disorders overlap clinically but require different diagnostic reasoning."))
            break
        }
        "Haematology : Approach to Leukogram Changes Part A|WBC abnormalities|leukopenia|leukocytosis|leukogram patterns" {
            $quiz.Add((New-Mcq "Leukocytosis means:" @("An increased white blood cell count", "A reduced packed cell volume", "An increased platelet count", "A reduced albumin concentration") 0 "Correct. Leukocytosis is an increase in circulating white blood cells."))
            $quiz.Add((New-Mcq "Why are leukogram patterns clinically useful?" @("They can help distinguish inflammation, stress, and other disease processes", "They replace blood smear review completely", "They are only relevant in transfusion medicine", "They have no diagnostic value without imaging") 0 "Correct. Recognising leukogram patterns helps interpret likely underlying processes."))
            break
        }
        "Blood Transfusion: Part A|blood products|blood types|transfusion reactions|during a transfusion" {
            $quiz.Add((New-Mcq "Why must blood products be used responsibly in veterinary practice?" @("They are limited biological resources and inappropriate use can harm patients", "They are risk free once stored", "Every anaemic patient needs a transfusion", "Compatibility is irrelevant if the donor is healthy") 0 "Correct. Blood products are valuable, limited resources and carry real risks, so they must be used appropriately."))
            $quiz.Add((New-Mcq "A major reason incompatible blood can be dangerous is that it may trigger:" @("An acute transfusion reaction with potentially severe consequences", "Improved oxygen delivery without risk", "Immediate correction of coagulopathy in every case", "No clinically relevant response") 0 "Correct. Incompatible blood can cause serious and potentially fatal transfusion reactions."))
            break
        }
        "Anaesthesia: Applied Discussion Session|pre-anaesthetic plan|pre-medication and induction protocol|maintenance of anaesthesia|recovery from anaesthesia" {
            $quiz.Add((New-Mcq "When building an anaesthetic plan for a case, the best starting point is to consider the:" @("Patient factors, procedure, and major risks", "Most familiar protocol regardless of case", "Cheapest drug combination only", "Recovery phase alone") 0 "Correct. Good anaesthetic planning starts with patient assessment, procedure needs, and likely risks."))
            $quiz.Add((New-Mcq "An analgesic plan should be considered during recovery because pain management:" @("Remains important after the procedure as well as during it", "Stops being relevant once anaesthesia ends", "Is separate from recovery care", "Only matters if surgery was orthopaedic") 0 "Correct. Recovery planning should include analgesia because pain management continues after anaesthesia."))
            break
        }
        "Bovine Distal Limb|bovine distal limb" {
            $quiz.Add((New-Mcq "Why is precise anatomical terminology important when describing the bovine distal limb?" @("It allows accurate communication of location, structures, and lesions", "It only matters in radiology reports", "Common language is always sufficient for procedures", "Terminology is unrelated to nerve blocks or examination") 0 "Correct. Accurate terminology is essential for clear communication in anatomy, examination, and clinical procedures."))
            $quiz.Add((New-Mcq "Knowledge of the vessels and nerves of the bovine distal limb is clinically useful because it supports:" @("Assessment of sensation, blood supply, and regional procedures", "Only hoof trimming style", "Only business planning", "Replacement of all palpation") 0 "Correct. Neurovascular anatomy is important for examination and regional clinical techniques."))
            break
        }
        default {
            throw "No explicit quiz template found for title '$Title' and ILO '$clean'."
        }
    }

    return @($quiz | Select-Object -First 2)
}

function Normalize-QuizBankText {
    param([string]$Text)

    $rawValue = if ($null -eq $Text) { "" } else { $Text }
    $value = $rawValue -replace "[^\u0000-\u007F]", ""
    $value = $value -replace "\s+", " "
    return $value.Trim()
}

function Get-QuizBankKey {
    param(
        [string]$Week,
        [string]$ContentType,
        [string]$Title,
        [string]$Ilo
    )

    return @(
        (Normalize-QuizBankText $Week).ToLowerInvariant(),
        (Normalize-QuizBankText $ContentType).ToLowerInvariant(),
        (Normalize-QuizBankText $Title).ToLowerInvariant(),
        (Normalize-QuizBankText $Ilo).ToLowerInvariant()
    ) -join "||"
}

function Get-QuizBankIndex {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $index = @{}
    if (-not (Test-Path $Path)) {
        return $index
    }

    $raw = Get-Content $Path -Raw
    if (-not $raw.Trim()) {
        return $index
    }

    $entries = $raw | ConvertFrom-Json
    foreach ($entry in @($entries)) {
        $key = Get-QuizBankKey -Week $entry.week -ContentType $entry.contentType -Title $entry.title -Ilo $entry.ilo
        $index[$key] = @($entry.quiz)
    }

    return $index
}

function Get-CombinedQuizBankIndex {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RootPath
    )

    $combined = @{}
    $primaryName = [System.IO.Path]::GetFileName($RootPath)
    $directory = Split-Path -Parent $RootPath
    if (-not $directory) {
        $directory = $PSScriptRoot
    }

    $bankFiles = New-Object System.Collections.Generic.List[string]
    if (Test-Path $RootPath) {
        $bankFiles.Add((Resolve-Path $RootPath).Path)
    }

    $extraFiles = Get-ChildItem -Path $directory -Filter "ilo-quiz-bank-*.json" |
        Sort-Object @{ Expression = { if ($_.BaseName -eq "ilo-quiz-bank-targeted") { 1 } else { 0 } } }, Name
    foreach ($file in $extraFiles) {
        if ($file.Name -ieq $primaryName) {
            continue
        }
        $bankFiles.Add($file.FullName)
    }

    foreach ($filePath in $bankFiles) {
        $nextIndex = Get-QuizBankIndex -Path $filePath
        foreach ($key in $nextIndex.Keys) {
            $combined[$key] = $nextIndex[$key]
        }
    }

    return $combined
}

function Get-AuthoredQuizSet {
    param(
        [string]$Week,
        [string]$Ilo,
        [string]$Title,
        [string]$ContentType,
        [string]$OriginalTitle = ""
    )

    $key = Get-QuizBankKey -Week $Week -ContentType $ContentType -Title $Title -Ilo $Ilo
    if (-not $script:QuizBankIndex.ContainsKey($key) -and $OriginalTitle -and $OriginalTitle -ne $Title) {
        $fallbackKey = Get-QuizBankKey -Week $Week -ContentType $ContentType -Title $OriginalTitle -Ilo $Ilo
        if ($script:QuizBankIndex.ContainsKey($fallbackKey)) {
            $key = $fallbackKey
        }
    }
    if (-not $script:QuizBankIndex.ContainsKey($key)) {
        $clean = (Clean-IloText $Ilo).TrimEnd(".")
        throw "No authored quiz bank entry found for week '$Week', content type '$ContentType', title '$Title', and ILO '$clean'."
    }

    $quizSet = @($script:QuizBankIndex[$key] | Select-Object -First 2)
    $badPromptPatterns = @(
        '^Why ',
        '^What is a core principle',
        '^What should be included',
        '^Which answer best fits',
        '^Why is understanding',
        '^Why must normal reference ranges'
    )

    foreach ($quiz in $quizSet) {
        $prompt = [string]$quiz.prompt
        foreach ($pattern in $badPromptPatterns) {
            if ($prompt -match $pattern) {
                throw "Quiz quality check failed for week '$Week', content type '$ContentType', title '$Title', and ILO '$clean'. Generic prompt detected: '$prompt'"
            }
        }
    }

    return $quizSet
}

function Parse-IloSessions {
    param([System.Collections.Generic.List[string]]$Lines)

    $sessions = New-Object System.Collections.Generic.List[object]
    $currentWeek = "Unassigned"
    $i = 0

    while ($i -lt $Lines.Count) {
        $line = $Lines[$i]

        if ($line -match "^Week\s+(.+?):?$") {
            $currentWeek = "Week $($Matches[1].TrimEnd(':'))"
            $i++
            continue
        }

        if (Test-IsUrlLine $line) {
            $link = $line
            $rawContentType = if ($i + 1 -lt $Lines.Count) { [string]$Lines[$i + 1] } else { "" }
            $rawTitle = if ($i + 2 -lt $Lines.Count) { [string]$Lines[$i + 2] } else { "" }
            $contentType = Normalize-ContentType $rawContentType
            $title = if ($rawTitle) { (Clean-IloText $rawTitle).Trim() } else { "" }
            $originalTitle = $title
            $alternateLink = ""
            if ($contentType -eq "Unknown" -and (Test-IsKnownContentType $rawTitle)) {
                $contentType = Normalize-ContentType $rawTitle
                $title = (Clean-IloText $rawContentType).Trim()
                $originalTitle = $title
            } elseif ($contentType -eq "Unknown" -and (Test-IsIloLine $rawTitle)) {
                $contentType = "Lecture"
                $title = (Clean-IloText $rawContentType).Trim()
                $originalTitle = $title
            } elseif ($contentType -eq "Unknown") {
                $contentType = "Lecture"
            }
            if (Test-IsUrlLine $rawTitle) {
                $alternateLink = $rawTitle.Trim()
                if ($link -match "/outline/scorm/launchFrame" -and $alternateLink -match "/outline/edit/document/") {
                    $link = $alternateLink
                }
                $title = ""
            }
            if (-not $title) {
                $title = Get-SessionFallbackTitle -Week $currentWeek -ContentType $contentType -Link $link -AlternateLink $alternateLink
            }
            $title = Resolve-SessionTitle -Week $currentWeek -ContentType $contentType -Title $title -Link $link
            $cursor = $i + 3

            $ilos = New-Object System.Collections.Generic.List[string]
            while ($cursor -lt $Lines.Count -and
                $Lines[$cursor] -notmatch "^https?://" -and
                $Lines[$cursor] -notmatch "^Week\s+") {
                $rawLine = $Lines[$cursor]
                $clean = Clean-IloText $rawLine
                if ($clean) {
                    $isContinuation = $ilos.Count -gt 0 -and ((Test-IsSubpointLine $rawLine) -or -not (Test-IsIloLine $rawLine))
                    if ($isContinuation) {
                        $previous = $ilos[$ilos.Count - 1].TrimEnd(".")
                        $ilos[$ilos.Count - 1] = "$previous; $clean"
                    } else {
                        $ilos.Add($clean)
                    }
                }
                $cursor++
            }

            $sessions.Add([pscustomobject]@{
                Week = $currentWeek
                Link = $link
                ContentType = $contentType
                Title = $title
                OriginalTitle = $originalTitle
                ILOs = @($ilos)
            })

            $i = $cursor
            continue
        }

        $i++
    }

    return $sessions
}

$allSessions = New-Object System.Collections.Generic.List[object]
$seenSessionLinks = New-Object 'System.Collections.Generic.HashSet[string]'

$lines = Get-WordDocumentLines -Path $DocPath
foreach ($session in (Parse-IloSessions -Lines $lines)) {
    if ($seenSessionLinks.Add([string]$session.Link)) {
        $allSessions.Add($session)
    }
}

if (Test-Path $SupplementPath) {
    $supplementLines = Get-TextLines -Path $SupplementPath
    foreach ($session in (Parse-IloSessions -Lines $supplementLines)) {
        if ($seenSessionLinks.Add([string]$session.Link)) {
            $allSessions.Add($session)
        }
    }
}

$script:QuizBankIndex = Get-CombinedQuizBankIndex -RootPath $QuizBankPath

$entries = New-Object System.Collections.Generic.List[object]
$seenEntryKeys = New-Object 'System.Collections.Generic.HashSet[string]'
$entryId = 1
$unmatchedQuizItems = New-Object System.Collections.Generic.List[string]

foreach ($session in $allSessions) {
    foreach ($ilo in $session.ILOs) {
        $entryKey = "$($session.Week)|$($session.ContentType)|$($session.Title)|$($ilo)"
        if (-not $seenEntryKeys.Add($entryKey)) {
            continue
        }

        $quizSet = $null
        try {
            $quizSet = Get-AuthoredQuizSet -Week $session.Week -Ilo $ilo -Title $session.Title -ContentType $session.ContentType -OriginalTitle $session.OriginalTitle
        } catch {
            $unmatchedQuizItems.Add("[$($session.Week)] [$($session.ContentType)] $($session.Title) -> $ilo")
            continue
        }

        $entries.Add([pscustomobject]@{
            id = "ilo-$entryId"
            block = Get-BlockFromWeek -Week $session.Week
            week = $session.Week
            contentType = $session.ContentType
            title = $session.Title
            link = $session.Link
            ilo = $ilo
            quiz = $quizSet
        })
        $entryId++
    }
}

if ($unmatchedQuizItems.Count -gt 0) {
    [System.IO.File]::WriteAllLines((Join-Path $PSScriptRoot "quiz-bank-missing.txt"), @($unmatchedQuizItems), [System.Text.UTF8Encoding]::new($false))
    Write-Error "Quiz generation is incomplete. Add explicit quiz templates for these ILOs:"
    foreach ($item in $unmatchedQuizItems) {
        Write-Error $item
    }
    throw "Stopped because $($unmatchedQuizItems.Count) ILOs do not have explicit quiz templates."
}

$itemsArray = @()
$itemsArray += $entries

$payload = @{
    generatedAt = (Get-Date).ToString("s")
    sourceDocument = [string]$DocPath
    sessionCount = [int]$allSessions.Count
    iloCount = [int]$entries.Count
    items = $itemsArray
}

$json = $payload | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText($JsonOutputPath, $json, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText($JsOutputPath, "window.ILO_DATA = $json;`n", [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText((Join-Path $PSScriptRoot "quiz-bank-missing.txt"), "", [System.Text.UTF8Encoding]::new($false))

Write-Output "Wrote $($entries.Count) ILO items to:"
Write-Output $JsonOutputPath
Write-Output $JsOutputPath
