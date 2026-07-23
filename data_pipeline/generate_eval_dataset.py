import json
import random
import os

# Common MedDRA terms and synthetic patient phrases
SYNTHETIC_DATA = [
    {"meddra_pt": "Headache", "phrases": [
        "My head is pounding really badly.",
        "I have a severe migraine.",
        "Experiencing sharp pain in my temples.",
        "Got a splitting headache since this morning.",
        "My head hurts so much I can't think."
    ]},
    {"meddra_pt": "Nausea", "phrases": [
        "I feel like I'm going to throw up.",
        "My stomach is extremely upset.",
        "Feeling very sick to my stomach.",
        "I have a strong urge to vomit.",
        "Keep feeling nauseous after eating."
    ]},
    {"meddra_pt": "Fatigue", "phrases": [
        "I am completely exhausted all the time.",
        "Feeling super tired and drained.",
        "I have absolutely zero energy today.",
        "Experiencing extreme weariness.",
        "Just feeling wiped out and sluggish."
    ]},
    {"meddra_pt": "Dizziness", "phrases": [
        "The room is spinning.",
        "I feel very lightheaded when I stand up.",
        "Experiencing severe vertigo.",
        "I feel woozy and off balance.",
        "Got really dizzy and almost fell."
    ]},
    {"meddra_pt": "Rash", "phrases": [
        "I broke out in hives all over my arms.",
        "My skin is super itchy and red.",
        "Developed a patchy red rash on my chest.",
        "Got these itchy bumps everywhere.",
        "My skin is irritated and breaking out."
    ]},
    {"meddra_pt": "Insomnia", "phrases": [
        "I can't fall asleep at night.",
        "Tossing and turning, unable to sleep.",
        "Waking up constantly during the night.",
        "Having a lot of trouble sleeping.",
        "Suffering from severe sleeplessness."
    ]},
    {"meddra_pt": "Diarrhoea", "phrases": [
        "Having loose, watery stools frequently.",
        "My bowels are totally out of control.",
        "Got severe runs all day.",
        "Frequent trips to the bathroom with watery bowel movements.",
        "Experiencing bad diarrhea."
    ]},
    {"meddra_pt": "Palpitations", "phrases": [
        "My heart is racing really fast.",
        "I can feel my heart fluttering in my chest.",
        "Having irregular heartbeats.",
        "My chest is pounding rapidly.",
        "Experiencing rapid heart palpitations."
    ]}
]

def generate_dataset():
    dataset = []
    # Create individual records mapping phrase to MedDRA PT
    for item in SYNTHETIC_DATA:
        pt = item["meddra_pt"]
        for phrase in item["phrases"]:
            dataset.append({
                "patient_query": phrase,
                "ground_truth_pt": pt
            })
            
    # Shuffle the dataset
    random.seed(42)
    random.shuffle(dataset)
    
    # Perform 80/20 split
    split_idx = int(len(dataset) * 0.8)
    train_data = dataset[:split_idx]
    test_data = dataset[split_idx:]
    
    # Save to disk
    os.makedirs('data_pipeline/eval_data', exist_ok=True)
    
    with open('data_pipeline/eval_data/train.json', 'w') as f:
        json.dump(train_data, f, indent=4)
        
    with open('data_pipeline/eval_data/test.json', 'w') as f:
        json.dump(test_data, f, indent=4)
        
    print(f"Generated Synthetic Dataset:")
    print(f"Total samples: {len(dataset)}")
    print(f"Training set (80%): {len(train_data)} samples saved to train.json")
    print(f"Testing set (20%): {len(test_data)} samples saved to test.json")

if __name__ == "__main__":
    generate_dataset()
