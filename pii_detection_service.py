#!/usr/bin/env python3
"""
pii_detector_service.py: Core PII detection logic using the Piranha model.
Adapted from the user's script to be imported and run efficiently by a FastAPI server.
"""

import torch
from transformers import AutoTokenizer, AutoModelForTokenClassification
from typing import List, Dict, Optional, Tuple, Any

# Global variables to store the model and tokenizer
# These will be initialized once when the FastAPI server starts
MODEL_STATE = {
    "tokenizer": None,
    "model": None,
    "device": None,
    "id2label": None
}

# ---- Configuration ----
MODEL_NAME = "iiiorg/piiranha-v1-detect-personal-information"

def initialize_model():
    """Initializes the Piranha model and tokenizer on the appropriate device."""
    try:
        print("Initializing Piranha model...")
        
        # Determine device
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Load components
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForTokenClassification.from_pretrained(MODEL_NAME)
        
        # Move model to device and set evaluation mode
        model.to(device)
        model.eval()
        
        # Store configuration globally
        MODEL_STATE["tokenizer"] = tokenizer
        MODEL_STATE["model"] = model
        MODEL_STATE["device"] = device
        MODEL_STATE["id2label"] = model.config.id2label

        print(f"✅ Model loaded successfully on {device}")
        return True
    except Exception as e:
        print(f"❌ Error loading Piranha model: {e}")
        return False


def detect_pii(text: str, max_len: int = 512) -> List[Dict[str, Any]]:
    """
    Detects PII entities in the input text using the globally loaded Piranha model.
    The output format matches the expected PIIResult structure for the FastAPI endpoint.
    
    Args:
        text: The text string to analyze.
        max_len: Maximum token length for model chunking.
        
    Returns:
        A list of detected entities: [{"type": str, "value": str, "startOffset": int, "endOffsetInclusive": int}, ...]
    """
    model = MODEL_STATE["model"]
    tokenizer = MODEL_STATE["tokenizer"]
    device = MODEL_STATE["device"]
    id2label = MODEL_STATE["id2label"]

    if not model or not tokenizer:
        print("Model not initialized. Cannot perform detection.")
        return []
        
    if not text.strip():
        return []
    
    entities = []
    text_len = len(text)
    stride = max_len - 50  # Overlap for entities at chunk boundaries
    
    for chunk_start in range(0, text_len, stride):
        chunk_end = min(chunk_start + max_len, text_len)
        chunk_text = text[chunk_start:chunk_end]
        
        # Tokenize with offset mapping
        inputs = tokenizer(
            chunk_text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            return_offsets_mapping=True,
            return_attention_mask=True,
        )
        
        offset_mapping = inputs.pop("offset_mapping")[0].tolist()
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = model(**inputs)
        
        predictions = torch.argmax(outputs.logits, dim=-1)[0].cpu().tolist()
        
        # Build entities from BIO tags
        current_entity = None
        
        for token_idx, pred_id in enumerate(predictions):
            label = id2label[pred_id]
            token_start, token_end = offset_mapping[token_idx]
            
            # Skip special tokens and empty tokens
            if token_start == token_end:
                if current_entity:
                    entities.append(current_entity)
                    current_entity = None
                continue
            
            # Adjust offsets to original text position
            abs_start = chunk_start + token_start
            # endOffsetInclusive is defined as the last character index, 
            # so we use token_end directly which is 1 past the last character.
            abs_end = chunk_start + token_end
            
            if label == "O":
                if current_entity:
                    entities.append(current_entity)
                    current_entity = None
                continue
            
            # Extract base label (remove B-/I- prefix) and clean it up for 'type' field
            if label.startswith("B-") or label.startswith("I-"):
                base_label = label[2:].upper()
            else:
                base_label = label.upper()

            
            # Handle B- tags (start of entity)
            if label.startswith("B-"):
                if current_entity:
                    entities.append(current_entity)
                current_entity = {
                    "type": base_label,
                    "startOffset": abs_start,
                    "endOffsetInclusive": abs_end - 1, # Convert exclusive end to inclusive
                }
            # Handle I- tags (continuation)
            elif label.startswith("I-"):
                if current_entity and current_entity["type"] == base_label:
                    # Extend current entity, update inclusive end
                    current_entity["endOffsetInclusive"] = abs_end - 1
                else:
                    # Orphan I- tag, treat as new entity
                    if current_entity:
                        entities.append(current_entity)
                    current_entity = {
                        "type": base_label,
                        "startOffset": abs_start,
                        "endOffsetInclusive": abs_end - 1,
                    }
            # Handle tags without prefix (should be rare/O-equivalent in BIO)
            else:
                if current_entity:
                    entities.append(current_entity)
                current_entity = {
                    "type": base_label,
                    "startOffset": abs_start,
                    "endOffsetInclusive": abs_end - 1,
                }
        
        if current_entity:
            entities.append(current_entity)
        
        if chunk_end >= text_len:
            break
    
    # Final cleanup: add 'value' field and merge overlapping/adjacent spans
    final_entities = []
    
    # 1. Merge overlapping/adjacent entities of the same type
    entities.sort(key=lambda x: x["startOffset"])
    
    if entities:
        merged_entity = entities[0]
        for next_entity in entities[1:]:
            # Check for overlap or adjacency and same type
            is_overlap = next_entity["startOffset"] <= merged_entity["endOffsetInclusive"] + 1
            is_same_type = next_entity["type"] == merged_entity["type"]

            if is_overlap and is_same_type:
                # Merge: Extend the end of the current merged span
                merged_entity["endOffsetInclusive"] = max(merged_entity["endOffsetInclusive"], next_entity["endOffsetInclusive"])
            else:
                # Finalize the current merged entity
                merged_entity["value"] = text[merged_entity["startOffset"]:merged_entity["endOffsetInclusive"] + 1]
                final_entities.append(merged_entity)
                # Start new merged entity
                merged_entity = next_entity
        
        # Add the last merged entity
        merged_entity["value"] = text[merged_entity["startOffset"]:merged_entity["endOffsetInclusive"] + 1]
        final_entities.append(merged_entity)


    # 2. Add 'value' field for simple cases (if no merging occurred or for clarity)
    # The block above handles merging and adds the value field. 
    # If the block above was skipped (entities was empty), final_entities is correctly empty.

    return final_entities
