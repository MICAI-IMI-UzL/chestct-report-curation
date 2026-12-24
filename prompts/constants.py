REGIONS = [
    'abdomen',
    'bone',
    'breast',
    'esophagus',
    'heart',
    'lung',
    'mediastinum',
    'pleura',
    'thyroid',
    'trachea and bronchie',
    'others'
]

FINDINGS = [
    "Medical device in the chest/ lung",
    "Arterial wall calcification",
    "Cardiomegaly",
    "Pericardial effusion",
    "Coronary artery wall calcification",
    "Hiatal hernia",
    "Lymphadenopathy in the mediastinum",
    "Emphysema",
    "Atelectasis",
    "Lung nodule",
    "Lung opacity",
    "Pulmonary fibrotic sequela",
    "Pleural effusion",
    "Mosaic attenuation pattern",
    "Peribronchial thickening",
    "Consolidation",
    "Bronchiectasis",
    "Interlobular septal thickening",
]


FINDING_DESCRIPTIONS = {
    "Medical device in the chest/ lung": {
        "description": "Presence of implanted or foreign medical devices or materials within the chest.",
        "typical_phrases": [
            "central venous catheter",
            "pacemaker leads",
            "endotracheal tube",
            "chest tube in place",
            "surgical clips",
            "prosthetic valve",
            "metallic hardware"
        ]
    },
    "Arterial wall calcification": {
        "description": "Calcified atherosclerotic changes involving major thoracic arteries.",
        "typical_phrases": [
            "atherosclerosis",
            "aortic calcifications",
            "calcified arterial walls",
            "atherosclerotic calcification of the aorta",
            "vascular calcifications"
        ]
    },
    "Cardiomegaly": {
        "description": "Enlargement of the cardiac silhouette.",
        "typical_phrases": [
            "cardiomegaly",
            "enlarged heart",
            "increased cardiac size",
            "heart size is enlarged"
        ]
    },
    "Pericardial effusion": {
        "description": "Abnormal fluid accumulation within the pericardial sac.",
        "typical_phrases": [
            "pericardial effusion",
            "fluid in the pericardial sac",
            "small pericardial fluid collection"
        ]
    },
    "Coronary artery wall calcification": {
        "description": "Calcified plaques within the coronary artery walls.",
        "typical_phrases": [
            "coronary sclerosis",
            "coronary artery calcifications",
            "calcified coronary plaques",
            "coronary atherosclerosis"
        ]
    },
    "Hiatal hernia": {
        "description": "Herniation of the stomach through the esophageal hiatus.",
        "typical_phrases": [
            "hiatal hernia",
            "gastric herniation through the hiatus",
            "portion of stomach in the thorax"
        ]
    },
    "Lymphadenopathy in the mediastinum": {
        "description": "Enlarged lymph nodes within the mediastinum or hila.",
        "typical_phrases": [
            "mediastinal lymphadenopathy",
            "enlarged hilar lymph nodes",
            "pathologic lymph nodes"
        ]
    },
    "Emphysema": {
        "description": "Destruction of alveolar walls with resulting airspace enlargement.",
        "typical_phrases": [
            "emphysematous changes",
            "paraseptal emphysema",
            "centrilobular emphysema",
            "hyperlucent lungs"
        ]
    },
    "Atelectasis": {
        "description": "Partial or complete collapse of lung parenchyma.",
        "typical_phrases": [
            "atelectasis",
            "subsegmental atelectasis",
            "dependent atelectasis",
            "volume loss"
        ]
    },
    "Lung nodule": {
        "description": "A focal, rounded pulmonary opacity measuring up to 3 cm.",
        "typical_phrases": [
            "micronodule",
            "pulmonary nodule",
            "lung nodule",
            "solid nodule",
            "subcentimeter nodule",
            "granuloma"
        ]
    },
    "Lung opacity": {
        "description": "Increased lung attenuation not meeting criteria for consolidation.",
        "typical_phrases": [
            "ground-glass opacity",
            "pulmonary opacity",
            "patchy opacities",
            "ill-defined opacity"
        ]
    },
    "Pulmonary fibrotic sequela": {
        "description": "Chronic scarring and architectural distortion of the lung.",
        "typical_phrases": [
            "fibrotic changes",
            "pulmonary fibrosis",
            "scarring",
            "architectural distortion"
        ]
    },
    "Pleural effusion": {
        "description": "Abnormal accumulation of fluid in the pleural space.",
        "typical_phrases": [
            "pleural effusion",
            "small right pleural effusion",
            "bilateral pleural fluid"
        ]
    },
    "Mosaic attenuation pattern": {
        "description": "Patchwork appearance of lung attenuation due to airway or vascular disease.",
        "typical_phrases": [
            "mosaic attenuation",
            "mosaic perfusion pattern",
            "heterogeneous lung attenuation"
        ]
    },
    "Peribronchial thickening": {
        "description": "Thickening of bronchial walls often due to inflammation or edema.",
        "typical_phrases": [
            "peribronchial thickening",
            "bronchial wall thickening",
            "thickened bronchovascular bundles"
        ]
    },
    "Consolidation": {
        "description": "Homogeneous increase in lung attenuation obscuring vessels and airways.",
        "typical_phrases": [
            "consolidation",
            "airspace consolidation",
            "lobar consolidation"
        ]
    },
    "Bronchiectasis": {
        "description": "Permanent abnormal dilation of the bronchi.",
        "typical_phrases": [
            "bronchiectasis",
            "dilated bronchi",
            "cylindrical bronchiectasis",
            "signet ring sign"
        ]
    },
    "Interlobular septal thickening": {
        "description": "Thickening of the interlobular septa due to fluid, fibrosis, or infiltration.",
        "typical_phrases": [
            "interlobular septal thickening",
            "septal thickening",
            "smooth septal lines"
        ]
    }
}