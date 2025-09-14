import csv
import os

def main_menu():
    print("=" * 40)
    print("LEGO CSV Tool")
    print("=" * 40)
    print("[1] Prepare to translation")
    print("[2] Remove columns")
    print("[3] Merge CSVs")
    print("[0] Exit")
    print("=" * 40)
    
    choice = input("Select function: ")
    
    if choice == "1":
        prepare_to_translation()
    elif choice == "2":
        remove_columns()
    elif choice == "3":
        merge_csvs()
    elif choice == "0":
        print("Goodbye!")
        return
    else:
        print("Invalid choice!")
        main_menu()

def prepare_to_translation():
    print("\n--- Prepare to translation ---")
    
    file_path = input("Enter CSV file path (e.g., TEST.CSV): ")
    
    if not os.path.exists(file_path):
        print(f"File {file_path} not found!")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            
            if not headers:
                print("Could not read file headers!")
                return
            
            print("\nAvailable fields in file:")
            for i, header in enumerate(headers, 1):
                print(f"[{i}] {header}")
            
            print("\nSelect CONTEXT field configuration:")
            print("[1] Use default fields (PLATFORM | TYPE\\\\n\\\\nPOLISH)")
            print("[2] Select fields manually")
            
            context_choice = input("Your choice: ")
            
            if context_choice == "1":
                context_fields = ["PLATFORM", "TYPE", "POLISH"]
            elif context_choice == "2":
                context_fields = select_custom_fields(headers)
            else:
                print("Invalid choice, using default settings")
                context_fields = ["PLATFORM", "TYPE", "POLISH"]
            
            create_translation_file(file_path, context_fields)
            
    except Exception as e:
        print(f"Error processing file: {e}")

def select_custom_fields(headers):
    print("\nSelect fields for CONTEXT (comma separated, e.g.: 1,3,5):")
    for i, header in enumerate(headers, 1):
        print(f"[{i}] {header}")
    
    selection = input("Field numbers: ")
    
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(",")]
        selected_fields = [headers[i] for i in indices if 0 <= i < len(headers)]
        
        if not selected_fields:
            print("No fields selected, using defaults")
            return ["PLATFORM", "TYPE", "POLISH"]
        
        return selected_fields
    except ValueError:
        print("Invalid format, using default fields")
        return ["PLATFORM", "TYPE", "POLISH"]

def create_translation_file(input_file, context_fields):
    # Handle both .csv and .CSV extensions
    if input_file.lower().endswith('.csv'):
        output_file = input_file[:-4] + '_translation.csv'
    else:
        output_file = input_file + '_translation.csv'
    
    try:
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8', newline='') as outfile:
            
            reader = csv.DictReader(infile)
            writer = csv.writer(outfile, quoting=csv.QUOTE_ALL)
            
            writer.writerow(['KEY', 'ENGLISH', 'TRANSLATION', 'CONTEXT'])
            
            for row in reader:
                key = row.get('LABEL', '')
                english = row.get('ENGLISH', '')
                
                context_parts = []
                for field in context_fields:
                    value = row.get(field, '')
                    if value:
                        context_parts.append(value)
                
                if len(context_parts) >= 3:
                    context = f"{context_parts[0]} | {context_parts[1]}\\n\\n{context_parts[2]}"
                elif len(context_parts) == 2:
                    context = f"{context_parts[0]} | {context_parts[1]}"
                else:
                    context = " | ".join(context_parts)
                
                writer.writerow([key, english, '', context])
            
        print(f"\nTranslation file created: {output_file}")
        
    except Exception as e:
        print(f"Error creating file: {e}")

def remove_columns():
    print("\n--- Remove columns ---")
    
    file_path = input("Enter CSV file path (e.g., TEST.CSV): ")
    
    if not os.path.exists(file_path):
        print(f"File {file_path} not found!")
        return
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            
            if not headers:
                print("Could not read file headers!")
                return
            
            print("\nAvailable columns:")
            for i, header in enumerate(headers, 1):
                print(f"[{i}] {header}")
            
            selection = input("\nEnter column numbers to remove (comma separated, e.g.: 10,11,12): ")
            
            try:
                indices_to_remove = [int(x.strip()) - 1 for x in selection.split(",")]
                columns_to_remove = [headers[i] for i in indices_to_remove if 0 <= i < len(headers)]
                
                if not columns_to_remove:
                    print("No valid columns selected!")
                    return
                
                print(f"\nColumns to clear (headers will remain): {', '.join(columns_to_remove)}")
                confirm = input("Continue? (y/n): ")
                
                if confirm.lower() != 'y':
                    print("Operation cancelled.")
                    return
                
                create_file_without_columns(file_path, columns_to_remove)
                
            except ValueError:
                print("Invalid format! Please use comma separated numbers.")
                return
            
    except Exception as e:
        print(f"Error processing file: {e}")

def create_file_without_columns(input_file, columns_to_remove):
    # Handle both .csv and .CSV extensions
    if input_file.lower().endswith('.csv'):
        output_file = input_file[:-4] + '_removed.csv'
    else:
        output_file = input_file + '_removed.csv'
    
    try:
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8', newline='') as outfile:
            
            reader = csv.DictReader(infile)
            
            # Keep all headers but clear data in removed columns
            all_headers = reader.fieldnames
            
            writer = csv.writer(outfile, quoting=csv.QUOTE_ALL)
            writer.writerow(all_headers)
            
            # Write data rows with empty strings for removed columns
            for row in reader:
                new_row = []
                for header in all_headers:
                    if header in columns_to_remove:
                        new_row.append("")  # Empty string for removed columns
                    else:
                        new_row.append(row[header])  # Original data for kept columns
                writer.writerow(new_row)
            
        print(f"\nFile with cleared columns created: {output_file}")
        print(f"Cleared columns: {', '.join(columns_to_remove)}")
        
    except Exception as e:
        print(f"Error creating file: {e}")

def merge_csvs():
    print("\n--- Merge CSVs ---")
    
    original_file = input("Enter original CSV file path (e.g., TEST.CSV): ")
    translated_file = input("Enter translated CSV file path (e.g., TEST_translation.csv): ")
    
    if not os.path.exists(original_file):
        print(f"Original file {original_file} not found!")
        return
    
    if not os.path.exists(translated_file):
        print(f"Translated file {translated_file} not found!")
        return
    
    try:
        # Read original file to get headers
        with open(original_file, 'r', encoding='utf-8') as f:
            original_reader = csv.DictReader(f)
            original_headers = original_reader.fieldnames
            
        print("\nAvailable columns in original file:")
        for i, header in enumerate(original_headers, 1):
            print(f"[{i}] {header}")
        
        print("\nSelect target columns for translation:")
        print("[1] Default (ENGLISH only)")
        print("[2] Custom selection")
        
        choice = input("Your choice: ")
        
        if choice == "1":
            target_columns = ["ENGLISH"]
        elif choice == "2":
            target_columns = select_target_columns(original_headers)
        else:
            print("Invalid choice, using default (ENGLISH)")
            target_columns = ["ENGLISH"]
        
        print(f"\nTarget columns for translation: {', '.join(target_columns)}")
        
        # Ask about clearing columns before merging
        clear_choice = input("Do you want to clear some columns before merging? (y/n): ")
        columns_to_clear = []
        
        if clear_choice.lower() == 'y':
            columns_to_clear = select_columns_to_clear(original_headers)
        
        confirm = input("Continue with merge? (y/n): ")
        
        if confirm.lower() != 'y':
            print("Operation cancelled.")
            return
        
        merge_translation_data(original_file, translated_file, target_columns, columns_to_clear)
        
    except Exception as e:
        print(f"Error processing files: {e}")

def select_target_columns(headers):
    print("\nSelect columns to replace with translations (comma separated, e.g.: 4,5):")
    for i, header in enumerate(headers, 1):
        print(f"[{i}] {header}")
    
    selection = input("Column numbers: ")
    
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(",")]
        selected_columns = [headers[i] for i in indices if 0 <= i < len(headers)]
        
        if not selected_columns:
            print("No valid columns selected, using default (ENGLISH)")
            return ["ENGLISH"]
        
        return selected_columns
    except ValueError:
        print("Invalid format, using default (ENGLISH)")
        return ["ENGLISH"]

def select_columns_to_clear(headers):
    print("\nSelect columns to clear (comma separated, e.g.: 10,11,12):")
    for i, header in enumerate(headers, 1):
        print(f"[{i}] {header}")
    
    selection = input("Column numbers to clear: ")
    
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(",")]
        selected_columns = [headers[i] for i in indices if 0 <= i < len(headers)]
        
        if selected_columns:
            print(f"Columns to clear: {', '.join(selected_columns)}")
        
        return selected_columns
    except ValueError:
        print("Invalid format, no columns will be cleared")
        return []

def parse_context(context_text):
    """Parse PLATFORM and TYPE from CONTEXT field format: 'PLATFORM | TYPE\\n\\n...'"""
    if not context_text:
        return "", ""
    
    # Split by literal \n\n first
    parts = context_text.split("\\n\\n")
    if len(parts) < 1:
        return "", ""
    
    # Get the first part which should be "PLATFORM | TYPE"
    first_part = parts[0]
    
    # Split by " | " to get platform and type
    if " | " in first_part:
        platform, type_part = first_part.split(" | ", 1)
        return platform.strip(), type_part.strip()
    
    return "", ""

def merge_translation_data(original_file, translated_file, target_columns, columns_to_clear=[]):
    # Handle file naming
    if original_file.lower().endswith('.csv'):
        output_file = original_file[:-4] + '_merged.csv'
    else:
        output_file = original_file + '_merged.csv'
    
    try:
        # Read translated data and create lookup dictionary
        translation_lookup = {}
        with open(translated_file, 'r', encoding='utf-8') as f:
            translated_reader = csv.DictReader(f)
            
            for row in translated_reader:
                key = row.get('KEY', '').strip()
                translation = row.get('TRANSLATION', '').strip()
                context = row.get('CONTEXT', '').strip()
                
                if key and translation:  # Only process rows with non-empty key and translation
                    platform, type_part = parse_context(context)
                    lookup_key = f"{key}|{platform}|{type_part}"
                    translation_lookup[lookup_key] = translation
        
        print(f"Loaded {len(translation_lookup)} translations from translated file")
        
        # Process original file and apply translations
        matched_count = 0
        total_count = 0
        
        with open(original_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8', newline='') as outfile:
            
            original_reader = csv.DictReader(infile)
            writer = csv.writer(outfile, quoting=csv.QUOTE_ALL)
            
            # Write headers
            writer.writerow(original_reader.fieldnames)
            
            # Process each row
            for row in original_reader:
                total_count += 1
                
                # Create lookup key for this row
                label = row.get('LABEL', '').strip()
                platform = row.get('PLATFORM', '').strip()
                type_part = row.get('TYPE', '').strip()
                lookup_key = f"{label}|{platform}|{type_part}"
                
                # Check if we have translation for this key
                translation = translation_lookup.get(lookup_key, "")
                
                # Update target columns and clear specified columns
                new_row = []
                for header in original_reader.fieldnames:
                    if header in target_columns:
                        if translation:
                            new_row.append(translation)
                            if total_count <= 10:  # Log first few matches for debugging
                                print(f"Matched: {label} -> {translation}")
                            matched_count += 1
                        else:
                            # Keep original value if no translation found
                            new_row.append(row[header])
                    elif header in columns_to_clear:
                        # Clear this column (set to empty string)
                        new_row.append("")
                    else:
                        new_row.append(row[header])
                
                writer.writerow(new_row)
        
        print(f"\nMerged file created: {output_file}")
        print(f"Total rows processed: {total_count}")
        print(f"Translations applied: {matched_count}")
        print(f"Target columns: {', '.join(target_columns)}")
        if columns_to_clear:
            print(f"Cleared columns: {', '.join(columns_to_clear)}")
        
    except Exception as e:
        print(f"Error creating merged file: {e}")

if __name__ == "__main__":
    main_menu()