# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dmitriy Polienko <polienko.dd@gmail.com>

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import json
from pathlib import Path
from datetime import datetime

class Strings:
    NO_GROUP = "(no group)"
    ADD_GROUP = "➕"
    ADD_CHECKLIST = "➕"
    ADD_ITEM = "➕"
    EDIT = "✏️"
    DELETE = "🗑️"
    HEADER = "Header"
    MOVE_UP = "⬆️"
    MOVE_DOWN = "⬇️"
    MOVE_TOP = "⏫"
    MOVE_BOTTOM = "⏬"
    SELECT_ALL = "Select all"
    UNSELECT_ALL = "❔"
    NOTE = "Note"
    TO_HTML = "🌐"
    PIN = "📌"
    NEW_GROUP_TITLE = "New Group"
    NEW_CHECKLIST_TITLE = "New Checklist"
    NEW_ITEM_TITLE = "New Item"
    EDIT_ITEM_TITLE = "Edit Item"
    ENTER_NAME = "Enter name:"
    ENTER_TEXT = "Enter text:"
    CONFIRM_DELETE = "Confirm delete"
    DELETE_ITEM = "Delete selected item?"
    DELETE_NOTES_TITLE = "Delete notes"
    DELETE_NOTES_PROMPT = "Select items to delete:"
    DELETE_ALL_NOTES = "ALL NOTES"
    DELETE_ERRORS = "Errors"
    DELETE_WARNINGS = "Warnings"
    DELETE_COMMENTS = "Comments"
    ERROR = "Error"
    GROUP_EXISTS = "Group already exists"
    CHECKLIST_EXISTS = "Checklist already exists"
    HTML_SAVED = "HTML saved"
    HTML_SAVED_MSG = "HTML file has been saved successfully!"
    PRIORITY_NO = "Low (default)"
    PRIORITY_HIGH = "High (❗❗)"
    PRIORITY_MEDIUM = "Medium (❗)"
    SELECT_PRIORITY = "Select priority:"
    CHECKBOX_YES = "Yes (✔️)"
    CHECKBOX_NO = "No (❌)"
    CHECKBOX_SKIP = "Skip (❔)"
    SELECT_STATUS = "Select status:"
    SELECT_TYPE = "Select item type:"
    SELECT_NOTE_TYPE = "Select note type:"
    TYPE_CHECKBOX = "Checkbox"
    TYPE_NOTE = "Note"
    TYPE_HEADER = "Header"
    NOTE_ERROR = "Error (red)"
    NOTE_WARNING = "Warning (orange)"
    NOTE_COMMENT = "Comment (gray)"

class Model:
    def __init__(self):
        self.settings_file = Path(__file__).with_suffix('.json')
        self.settings = self.load_settings()
        self.current_group = self.settings.get('current_group', Strings.NO_GROUP)
        self.current_checklist = self.settings.get('current_checklist', '')
        self.pinned = self.settings.get('pinned', False)
        self.items = []
        
    def load_settings(self):
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_settings(self):
        self.settings['current_group'] = self.current_group
        self.settings['current_checklist'] = self.current_checklist
        self.settings['pinned'] = self.pinned
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f)
        except:
            pass
    
    def get_groups(self):
        groups = [Strings.NO_GROUP]
        current_dir = Path.cwd()
        for item in current_dir.iterdir():
            if item.is_dir():
                groups.append(item.name)
        return groups
    
    def get_checklists(self):
        checklists = []
        if self.current_group == Strings.NO_GROUP:
            folder = Path.cwd()
        else:
            folder = Path.cwd() / self.current_group
        
        if folder.exists():
            for file in folder.iterdir():
                if file.is_file() and file.name.startswith('checklist_') and file.suffix == '.txt':
                    name = file.stem[10:]
                    checklists.append(name)
        return checklists
    
    def load_checklist(self):
        self.items = []
        if not self.current_checklist:
            return
        
        file_path = self.get_checklist_path()
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.rstrip('\n')
                        if line.startswith('### ') and line.endswith(' ###'):
                            self.items.append({'type': 'header', 'text': line[4:-4]})
                        elif line.startswith('* '):
                            self.items.append({'type': 'note', 'text': line[2:], 'note_type': 'error'})
                        elif line.startswith('** '):
                            self.items.append({'type': 'note', 'text': line[3:], 'note_type': 'warning'})
                        elif line.startswith('*** '):
                            self.items.append({'type': 'note', 'text': line[4:], 'note_type': 'comment'})
                        elif line.startswith('+ ') or line.startswith('- ') or line.startswith('? '):
                            if line.startswith('+ '):
                                status = 'yes'
                                text_without_status = line[2:]
                            elif line.startswith('- '):
                                status = 'no'
                                text_without_status = line[2:]
                            else:
                                status = 'skip'
                                text_without_status = line[2:]
                            
                            priority = 'none'
                            display_text = text_without_status
                            
                            if text_without_status.startswith('❗❗ '):
                                priority = 'high'
                                display_text = text_without_status[3:]
                            elif text_without_status.startswith('❗ '):
                                priority = 'medium'
                                display_text = text_without_status[2:]
                            
                            self.items.append({
                                'type': 'item', 
                                'status': status,
                                'text': display_text,
                                'priority': priority
                            })
            except Exception as e:
                print(f"Error loading checklist: {e}")
                pass
    
    def save_checklist(self):
        if not self.current_checklist:
            return
        
        file_path = self.get_checklist_path()
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                for item in self.items:
                    if item['type'] == 'header':
                        f.write(f"### {item['text']} ###\n")
                    elif item['type'] == 'note':
                        note_type = item.get('note_type', 'error')
                        if note_type == 'error':
                            f.write(f"* {item['text']}\n")
                        elif note_type == 'warning':
                            f.write(f"** {item['text']}\n")
                        elif note_type == 'comment':
                            f.write(f"*** {item['text']}\n")
                    else:
                        status = item.get('status', 'skip')
                        priority = item.get('priority', 'none')
                        
                        if status == 'yes':
                            status_symbol = '+'
                        elif status == 'no':
                            status_symbol = '-'
                        else:
                            status_symbol = '?'
                            
                        if priority == 'high':
                            f.write(f"{status_symbol} ❗❗ {item['text']}\n")
                        elif priority == 'medium':
                            f.write(f"{status_symbol} ❗ {item['text']}\n")
                        else:
                            f.write(f"{status_symbol} {item['text']}\n")
        except Exception as e:
            print(f"Error saving checklist: {e}")
            pass
    
    def get_checklist_path(self):
        if self.current_group == Strings.NO_GROUP:
            folder = Path.cwd()
        else:
            folder = Path.cwd() / self.current_group
        return folder / f"checklist_{self.current_checklist}.txt"
    
    def create_group(self, name):
        if name == Strings.NO_GROUP:
            return False
        
        folder = Path.cwd() / name
        if folder.exists():
            return False
        
        folder.mkdir()
        return True
    
    def create_checklist(self, name):
        file_path = self.get_checklist_path_for_name(name)
        if file_path.exists():
            return False
        
        try:
            file_path.touch()
            return True
        except:
            return False
    
    def get_checklist_path_for_name(self, name):
        if self.current_group == Strings.NO_GROUP:
            folder = Path.cwd()
        else:
            folder = Path.cwd() / self.current_group
        return folder / f"checklist_{name}.txt"
    
    def toggle_item_status(self, index):
        if 0 <= index < len(self.items) and self.items[index]['type'] == 'item':
            current_status = self.items[index].get('status', 'skip')
            if current_status == 'skip':
                self.items[index]['status'] = 'yes'
            elif current_status == 'yes':
                self.items[index]['status'] = 'no'
            else:
                self.items[index]['status'] = 'skip'
            self.save_checklist()
            return True
        return False
    
    def set_item_status(self, index, status):
        if 0 <= index < len(self.items) and self.items[index]['type'] == 'item':
            if status in ['yes', 'no', 'skip']:
                self.items[index]['status'] = status
                self.save_checklist()
                return True
        return False
    
    def add_item(self, index, text, item_type='item', priority='none', status='skip', note_type='error'):
        if item_type == 'item':
            item = {'type': 'item', 'status': status, 'text': text, 'priority': priority}
        elif item_type == 'header':
            item = {'type': 'header', 'text': text}
        else:
            item = {'type': 'note', 'text': text, 'note_type': note_type}
        
        if index is None or index >= len(self.items):
            self.items.append(item)
            new_index = len(self.items) - 1
        else:
            self.items.insert(index + 1, item)
            new_index = index + 1
        self.save_checklist()
        return new_index
    
    def edit_item(self, index, text, item_type=None, priority='none', status=None, note_type=None):
        if 0 <= index < len(self.items):
            if item_type:
                self.items[index]['type'] = item_type
            
            if self.items[index]['type'] == 'item':
                self.items[index]['text'] = text
                self.items[index]['priority'] = priority
                if status is not None:
                    self.items[index]['status'] = status
            elif self.items[index]['type'] == 'note':
                self.items[index]['text'] = text
                if note_type is not None:
                    self.items[index]['note_type'] = note_type
            else:
                self.items[index]['text'] = text
            self.save_checklist()
    
    def delete_item(self, index):
        if 0 <= index < len(self.items):
            del self.items[index]
            self.save_checklist()
            return True
        return False
    
    def delete_notes_by_type(self, note_type):
        if note_type == 'all':
            indices_to_delete = [i for i, item in enumerate(self.items) if item['type'] == 'note']
        else:
            indices_to_delete = [i for i, item in enumerate(self.items) 
                               if item['type'] == 'note' and item.get('note_type') == note_type]
        
        for idx in sorted(indices_to_delete, reverse=True):
            del self.items[idx]
        
        if indices_to_delete:
            self.save_checklist()
            return len(indices_to_delete)
        return 0
    
    def move_item(self, from_idx, to_idx):
        if 0 <= from_idx < len(self.items) and 0 <= to_idx < len(self.items):
            item = self.items.pop(from_idx)
            self.items.insert(to_idx, item)
            self.save_checklist()
            return True
        return False
    
    def move_multiple_items(self, indices, direction):
        if not indices:
            return False
            
        indices = sorted(indices)
        
        if direction == -1:
            if 0 in indices:
                return False
                
            for idx in indices:
                self.move_item(idx, idx - 1)
            return True
            
        elif direction == 1:
            if len(self.items) - 1 in indices:
                return False
                
            for idx in reversed(indices):
                self.move_item(idx, idx + 1)
            return True
            
        return False
    
    def move_multiple_to_top(self, indices):
        if not indices or 0 in indices:
            return False
            
        indices = sorted(indices)
        moved_items = []
        for i in reversed(indices):
            moved_items.insert(0, self.items.pop(i))
        
        self.items = moved_items + self.items
        self.save_checklist()
        return True
    
    def move_multiple_to_bottom(self, indices):
        if not indices or len(self.items) - 1 in indices:
            return False
            
        indices = sorted(indices)
        moved_items = []
        for i in reversed(indices):
            moved_items.insert(0, self.items.pop(i))
        
        self.items = self.items + moved_items
        self.save_checklist()
        return True
    
    def unselect_all(self):
        for item in self.items:
            if item['type'] == 'item':
                item['status'] = 'skip'
        self.save_checklist()
    
    def export_to_html(self, file_path):
        try:
            html_content = self.generate_html_content()
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            return True
        except Exception as e:
            print(f"Error exporting to HTML: {e}")
            return False
    
    def generate_html_content(self):
        QA_MODE = True
        
        total_items = sum(1 for item in self.items if item['type'] == 'item')
        yes_items = sum(1 for item in self.items if item['type'] == 'item' and item.get('status') == 'yes')
        no_items = sum(1 for item in self.items if item['type'] == 'item' and item.get('status') == 'no')
        skip_items = sum(1 for item in self.items if item['type'] == 'item' and item.get('status') == 'skip')
        
        yes_percent = (yes_items / total_items * 100) if total_items > 0 else 0
        no_percent = (no_items / total_items * 100) if total_items > 0 else 0
        skip_percent = (skip_items / total_items * 100) if total_items > 0 else 0
        
        error_notes = sum(1 for item in self.items if item['type'] == 'note' and item.get('note_type') == 'error')
        warning_notes = sum(1 for item in self.items if item['type'] == 'note' and item.get('note_type') == 'warning')
        comment_notes = sum(1 for item in self.items if item['type'] == 'note' and item.get('note_type') == 'comment')
        total_notes = error_notes + warning_notes + comment_notes
        
        item_notes_map = {}
        current_item_index = -1
        
        for idx, item in enumerate(self.items):
            if item['type'] == 'item':
                current_item_index = idx
                item_notes_map[idx] = []
            elif item['type'] == 'note' and current_item_index != -1:
                item_notes_map[current_item_index].append(idx)
        
        current_date = datetime.now().strftime("%Y-%m-%d")
        current_time = datetime.now().strftime("%H:%M")
        timestamp = f"{current_date} {current_time}"
        
        yes_label = "Pass" if QA_MODE else "Completed"
        no_label = "Fail" if QA_MODE else "Not Completed"
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.current_checklist} - Checklist Report</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        html {{
            overflow-y: scroll;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.4;
            color: #333;
            background: #f5f7fa;
            padding: 10px;
            font-size: 14px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 6px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
            overflow: hidden;
            min-height: 400px;
        }}
        
        .header-compact {{
            background: linear-gradient(to right, #4a6fa5, #3a5985);
            color: white;
            padding: 12px 20px;
        }}
        
        .header-title {{
            font-size: 1.5rem;
            font-weight: 600;
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        
        .header-subtitle {{
            font-size: 0.8rem;
            opacity: 0.9;
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        
        .header-subtitle i {{
            margin-right: 4px;
        }}
        
        .filter-buttons {{
            padding: 12px 20px;
            background: #f8f9fa;
            border-bottom: 1px solid #e0e0e0;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
            min-height: 74px;
        }}
        
        .filter-btn {{
            text-align: center;
            min-width: 70px;
            padding: 6px 10px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.2s ease;
            border: 2px solid transparent;
            background: white;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .filter-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 3px 6px rgba(0,0,0,0.15);
        }}
        
        .filter-btn.active {{
            font-weight: 600;
        }}
        
        .filter-value {{
            font-size: 1.6rem;
            font-weight: 600;
            margin-bottom: 2px;
        }}
        
        .filter-label {{
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .filter-total {{ 
            color: #495057;
            border-color: #495057;
        }}
        .filter-total.active {{ 
            background: rgba(73, 80, 87, 0.05); 
        }}
        
        .filter-yes {{ 
            color: #28a745;
            border-color: #28a745;
        }}
        .filter-yes.active {{ 
            background: rgba(40, 167, 69, 0.05); 
        }}
        
        .filter-no {{ 
            color: #dc3545;
            border-color: #dc3545;
        }}
        .filter-no.active {{ 
            background: rgba(220, 53, 69, 0.05); 
        }}
        
        .filter-skip {{ 
            color: #6c757d;
            border-color: #6c757d;
        }}
        .filter-skip.active {{ 
            background: rgba(108, 117, 125, 0.05); 
        }}
        
        .filter-notes {{ 
            color: #ff9800;
            border-color: #ff9800;
        }}
        .filter-notes.active {{ 
            background: rgba(255, 152, 0, 0.05); 
        }}
        
        .progress-compact {{
            margin: 10px 20px 12px 20px;
            background: #e9ecef;
            height: 6px;
            border-radius: 3px;
            overflow: hidden;
            position: relative;
        }}
        
        .progress-segment {{
            height: 100%;
            float: left;
        }}
        
        .progress-yes {{ background: #28a745; }}
        .progress-no {{ background: #dc3545; }}
        .progress-skip {{ background: #6c757d; }}
        
        .progress-labels-compact {{
            display: flex;
            justify-content: space-between;
            font-size: 0.7rem;
            color: #666;
            margin: 4px 20px 0 20px;
        }}
        
        .items-container {{
            padding: 15px 20px;
            min-height: 200px;
        }}
        
        .item-compact {{
            padding: 8px 0;
            border-bottom: 1px solid #f0f0f0;
            display: flex;
            align-items: center;
        }}
        
        .item-compact:hover {{
            background: #f9f9f9;
        }}
        
        .item-left-compact {{
            display: flex;
            align-items: center;
            min-width: 55px;
            flex-shrink: 0;
        }}
        
        .item-priority-compact {{
            width: 22px;
            text-align: center;
            font-size: 0.9rem;
        }}
        
        .item-checkbox-compact {{
            width: 20px;
            height: 20px;
            border-radius: 3px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.85rem;
            margin-left: 6px;
        }}
        
        .item-checkbox-compact.yes {{
            background: #28a745;
            color: white;
        }}
        
        .item-checkbox-compact.no {{
            background: #dc3545;
            color: white;
        }}
        
        .item-checkbox-compact.skip {{
            background: #6c757d;
            color: white;
        }}
        
        .item-text-compact {{
            flex: 1;
            padding: 0 8px;
            line-height: 1.3;
        }}
        
        .item-text-status-yes {{
            color: #28a745;
        }}
        
        .item-text-status-no {{
            color: #dc3545;
        }}
        
        .item-text-status-skip {{
            color: #6c757d;
        }}
        
        .priority-medium {{
            font-weight: bold;
        }}
        
        .priority-high {{
            font-weight: bold;
            font-size: 16px;
        }}
        
        .header-item-compact {{
            padding: 10px 0;
            margin: 12px 0 8px 0;
            border-bottom: 1px solid #4a6fa5;
            display: flex;
            align-items: center;
        }}
        
        .header-left-compact {{
            min-width: 25px;
            display: flex;
            justify-content: center;
        }}
        
        .header-icon-compact {{
            color: #4a6fa5;
            font-size: 1.3rem;
            font-weight: bold;
            margin-right: 10px;
        }}
        
        .header-text-compact {{
            flex: 1;
            font-size: 1.1rem;
            font-weight: 600;
            color: #4a6fa5;
        }}
        
        .note-compact {{
            padding: 8px 0;
            margin: 6px 0;
            display: flex;
            align-items: center;
            min-height: 24px;
            border-radius: 4px;
            color: inherit;
        }}
        
        .note-left-compact {{
            width: 55px;
            display: flex;
            align-items: center;
            justify-content: flex-start;
            flex-shrink: 0;
        }}
        
        .note-icon-compact {{
            display: none !important;
            font-size: 1rem;
            width: 20px;
            height: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-left: 28px;
        }}
        
        .note-text-compact {{
            flex: 1;
            line-height: 1.3;
            font-size: 0.9rem;
            padding: 0 8px;
            font-weight: bold;
        }}
        
        .note-error {{
            background-color: rgba(220, 53, 69, 0.15);
        }}
        
        .note-error .note-icon-compact,
        .note-error .note-text-compact {{
            color: #dc3545 !important;
        }}
        
        .note-warning {{
            background-color: rgba(255, 193, 7, 0.15);
        }}
        
        .note-warning .note-icon-compact,
        .note-warning .note-text-compact {{
            color: #ff9800 !important;
        }}
        
        .note-comment {{
            background-color: rgba(108, 117, 125, 0.15);
        }}
        
        .note-comment .note-icon-compact,
        .note-comment .note-text-compact {{
            color: #6c757d !important;
        }}
        
        .hidden {{
            display: none !important;
        }}
        
        .empty-state {{
            text-align: center;
            padding: 40px 20px;
            color: #6c757d;
            font-style: italic;
        }}
        
        @media (max-width: 768px) {{
            body {{
                padding: 8px;
            }}
            
            .header-compact, .filter-buttons, .items-container {{
                padding: 12px 15px;
            }}
            
            .filter-buttons {{
                min-height: 70px;
            }}
            
            .progress-compact, .progress-labels-compact {{
                margin-left: 15px;
                margin-right: 15px;
            }}
            
            .header-title {{
                font-size: 1.3rem;
            }}
            
            .header-subtitle {{
                font-size: 0.75rem;
                gap: 10px;
            }}
            
            .header-text-compact {{
                font-size: 1.05rem;
            }}
            
            .filter-btn {{
                min-width: 60px;
                padding: 5px 8px;
            }}
            
            .filter-value {{
                font-size: 1.4rem;
            }}
            
            .item-text-compact, .note-text-compact {{
                font-size: 0.85rem;
            }}
            
            .note-icon-compact {{
                margin-left: 25px;
            }}
            
            .priority-high {{
                font-size: 15px;
            }}
        }}
        
        @media (max-width: 480px) {{
            .filter-buttons {{
                justify-content: center;
                gap: 10px;
                min-height: 140px;
            }}
            
            .filter-btn {{
                min-width: 55px;
            }}
            
            .item-compact {{
                padding: 6px 0;
            }}
            
            .header-item-compact {{
                padding: 8px 0;
            }}
            
            .note-compact {{
                padding: 6px 0;
                margin: 4px 0;
            }}
            
            .note-icon-compact {{
                margin-left: 22px;
            }}
            
            .priority-high {{
                font-size: 14px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header-compact">
            <div class="header-title">
                <i class="fas fa-clipboard-check"></i>
                {self.current_checklist}
            </div>
            <div class="header-subtitle">
                <span><i class="fas fa-calendar-alt"></i> {current_date}</span>
                <span><i class="fas fa-clock"></i> {current_time}</span>
            </div>
        </div>
        
        <div class="filter-buttons">
            <div class="filter-btn filter-total active" data-filter="all" onclick="filterItems('all')">
                <div class="filter-value">{total_items}</div>
                <div class="filter-label">Total</div>
            </div>
            
            <div class="filter-btn filter-yes" data-filter="yes" onclick="filterItems('yes')">
                <div class="filter-value">{yes_items}</div>
                <div class="filter-label">{yes_label}</div>
            </div>
            
            <div class="filter-btn filter-no" data-filter="no" onclick="filterItems('no')">
                <div class="filter-value">{no_items}</div>
                <div class="filter-label">{no_label}</div>
            </div>
            
            <div class="filter-btn filter-skip" data-filter="skip" onclick="filterItems('skip')">
                <div class="filter-value">{skip_items}</div>
                <div class="filter-label">Skip</div>
            </div>
            
            <div class="filter-btn filter-notes" data-filter="notes" onclick="filterItems('notes')">
                <div class="filter-value">{total_notes}</div>
                <div class="filter-label">Notes</div>
            </div>
        </div>
        
        <div class="progress-compact">
            <div class="progress-segment progress-yes" style="width: {yes_percent:.1f}%"></div>
            <div class="progress-segment progress-no" style="width: {no_percent:.1f}%"></div>
            <div class="progress-segment progress-skip" style="width: {skip_percent:.1f}%"></div>
        </div>
        
        <div class="progress-labels-compact">
            <span>{yes_percent:.1f}% {yes_label}</span>
            <span>{no_percent:.1f}% {no_label}</span>
            <span>{skip_percent:.1f}% Skip</span>
        </div>
        
        <div class="items-container" id="itemsContainer">
"""
        
        item_counter = 0
        for idx, item in enumerate(self.items):
            if item['type'] == 'header':
                html += f"""
            <div class="header-item-compact" data-type="header" data-index="{idx}">
                <div class="header-left-compact">
                    <span class="header-icon-compact">#</span>
                </div>
                <div class="header-text-compact">{item['text']}</div>
            </div>
"""
                item_counter += 1
            elif item['type'] == 'note':
                note_type = item.get('note_type', 'error')
                icon = 'exclamation-circle'
                if note_type == 'warning':
                    icon = 'exclamation-triangle'
                elif note_type == 'comment':
                    icon = 'comment'
                
                parent_idx = -1
                for i in range(idx-1, -1, -1):
                    if self.items[i]['type'] == 'item':
                        parent_idx = i
                        break
                
                parent_status = self.items[parent_idx].get('status', 'skip') if parent_idx != -1 else 'skip'
                
                html += f"""
            <div class="note-compact note-{note_type}" data-type="note" data-note-type="{note_type}" data-parent-index="{parent_idx}" data-parent-status="{parent_status}" data-index="{idx}">
                <div class="note-left-compact">
                    <i class="fas fa-{icon} note-icon-compact"></i>
                </div>
                <div class="note-text-compact">{item['text']}</div>
            </div>
"""
                item_counter += 1
            else:
                status = item.get('status', 'skip')
                status_class = status
                status_icon = 'question'
                if status == 'yes':
                    status_icon = 'check'
                elif status == 'no':
                    status_icon = 'times'
                
                priority = item.get('priority', 'none')
                priority_class = ''
                if priority == 'high':
                    priority_class = 'priority-high'
                elif priority == 'medium':
                    priority_class = 'priority-medium'
                
                has_notes = idx in item_notes_map and len(item_notes_map[idx]) > 0
                
                html += f"""
            <div class="item-compact" data-type="item" data-status="{status}" data-has-notes="{str(has_notes).lower()}" data-index="{idx}">
                <div class="item-left-compact">
                    <div class="item-priority-compact"></div>
                    <div class="item-checkbox-compact {status_class}">
                        <i class="fas fa-{status_icon}"></i>
                    </div>
                </div>
                <div class="item-text-compact {priority_class} item-text-status-{status}">{item['text']}</div>
            </div>
"""
                item_counter += 1
        
        if item_counter == 0:
            html += """
            <div class="empty-state" id="emptyState">
                No items in this checklist
            </div>"""
        
        html += f"""
        </div>
    </div>
    
    <script>
        const itemNotesMap = {json.dumps(item_notes_map)};
        
        let currentFilter = 'all';
        
        function filterItems(filter) {{
            currentFilter = filter;
            
            document.querySelectorAll('.filter-btn').forEach(btn => {{
                btn.classList.remove('active');
            }});
            document.querySelector(`.filter-btn[data-filter="${{filter}}"]`).classList.add('active');
            
            const items = document.querySelectorAll('[data-type="item"], [data-type="header"], [data-type="note"]');
            const emptyState = document.getElementById('emptyState');
            
            items.forEach(item => {{
                item.classList.remove('hidden');
            }});
            
            if (emptyState) {{
                emptyState.classList.add('hidden');
            }}
            
            if (filter === 'all') {{
                return;
            }}
            
            items.forEach(item => {{
                item.classList.add('hidden');
            }});
            
            let hasVisibleItems = false;
            
            if (filter === 'notes') {{
                document.querySelectorAll('[data-type="item"]').forEach(item => {{
                    const hasNotes = item.getAttribute('data-has-notes') === 'true';
                    if (hasNotes) {{
                        item.classList.remove('hidden');
                        hasVisibleItems = true;
                        
                        const itemIndex = parseInt(item.getAttribute('data-index'));
                        if (itemNotesMap[itemIndex]) {{
                            itemNotesMap[itemIndex].forEach(noteIdx => {{
                                const note = document.querySelector(`[data-type="note"][data-index="${{noteIdx}}"]`);
                                if (note) {{
                                    note.classList.remove('hidden');
                                }}
                            }});
                        }}
                    }}
                }});
                
            }} else {{
                document.querySelectorAll('[data-type="item"]').forEach(item => {{
                    const status = item.getAttribute('data-status');
                    if (status === filter) {{
                        item.classList.remove('hidden');
                        hasVisibleItems = true;
                        
                        const itemIndex = parseInt(item.getAttribute('data-index'));
                        if (itemNotesMap[itemIndex]) {{
                            itemNotesMap[itemIndex].forEach(noteIdx => {{
                                const note = document.querySelector(`[data-type="note"][data-index="${{noteIdx}}"]`);
                                if (note) {{
                                    note.classList.remove('hidden');
                                }}
                            }});
                        }}
                    }}
                }});
            }}
            
            document.querySelectorAll('[data-type="header"]').forEach(header => {{
                const headerIndex = parseInt(header.getAttribute('data-index'));
                let showHeader = false;
                
                const allElements = document.querySelectorAll('[data-type="item"], [data-type="header"], [data-type="note"]');
                for (let i = 0; i < allElements.length; i++) {{
                    const elem = allElements[i];
                    if (parseInt(elem.getAttribute('data-index')) === headerIndex) {{
                        for (let j = i + 1; j < allElements.length; j++) {{
                            const nextElem = allElements[j];
                            if (nextElem.getAttribute('data-type') === 'header') {{
                                break;
                            }}
                            if (!nextElem.classList.contains('hidden')) {{
                                showHeader = true;
                                break;
                            }}
                        }}
                        break;
                    }}
                }}
                
                if (showHeader) {{
                    header.classList.remove('hidden');
                    hasVisibleItems = true;
                }}
            }});
            
            if (!hasVisibleItems) {{
                const itemsContainer = document.getElementById('itemsContainer');
                let emptyState = document.getElementById('emptyState');
                
                if (!emptyState) {{
                    emptyState = document.createElement('div');
                    emptyState.className = 'empty-state';
                    emptyState.id = 'emptyState';
                    itemsContainer.appendChild(emptyState);
                }}
                
                emptyState.textContent = `No ${{filter === 'notes' ? 'items with notes' : filter === 'yes' ? '{yes_label}' : filter === 'no' ? '{no_label}' : filter}} items found`;
                emptyState.classList.remove('hidden');
            }} else if (emptyState) {{
                emptyState.classList.add('hidden');
            }}
        }}
        
        document.addEventListener('DOMContentLoaded', function() {{
            filterItems('all');
            
            document.documentElement.style.overflowY = 'scroll';
        }});
    </script>
</body>
</html>"""
        
        return html
        

class CenteredDialog:
    def __init__(self, parent, title, prompt):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.result = None
        
        ttk.Label(self.dialog, text=prompt).pack(padx=10, pady=(10, 0))
        
        self.entry = ttk.Entry(self.dialog, width=30)
        self.entry.pack(padx=10, pady=10)
        self.entry.focus_set()
        
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=(0, 10))
        
        ttk.Button(btn_frame, text="OK", command=self.ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT, padx=5)
        
        self.dialog.bind('<Return>', lambda e: self.ok())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
        self.center_dialog(parent)
    
    def center_dialog(self, parent):
        self.dialog.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def ok(self):
        self.result = self.entry.get()
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()
    
    def show(self):
        self.dialog.wait_window()
        return self.result

class DeleteNotesDialog:
    def __init__(self, parent, title, prompt):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.result = None
        
        ttk.Label(self.dialog, text=prompt).pack(padx=10, pady=(10, 0))
        
        self.selection_var = tk.StringVar(value="all")
        
        selection_frame = ttk.Frame(self.dialog)
        selection_frame.pack(padx=10, pady=10)
        
        ttk.Radiobutton(selection_frame, text=Strings.DELETE_ALL_NOTES, 
                       variable=self.selection_var, value="all").pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(selection_frame, text=Strings.DELETE_ERRORS, 
                       variable=self.selection_var, value="error").pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(selection_frame, text=Strings.DELETE_WARNINGS, 
                       variable=self.selection_var, value="warning").pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(selection_frame, text=Strings.DELETE_COMMENTS, 
                       variable=self.selection_var, value="comment").pack(anchor=tk.W, padx=5, pady=2)
        
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=(0, 10))
        
        ttk.Button(btn_frame, text="Delete", command=self.delete).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT, padx=5)
        
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        self.dialog.bind('<Return>', lambda e: self.delete())
        
        self.center_dialog(parent)
    
    def center_dialog(self, parent):
        self.dialog.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def delete(self):
        self.result = self.selection_var.get()
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()
    
    def show(self):
        self.dialog.wait_window()
        return self.result

class ItemDialog:
    def __init__(self, parent, title, initial_text="", initial_item_type='item', 
                 initial_priority="none", initial_status="skip", initial_note_type="error"):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.result_text = None
        self.result_item_type = initial_item_type
        self.result_priority = initial_priority
        self.result_status = initial_status
        self.result_note_type = initial_note_type
        
        content_frame = ttk.Frame(self.dialog)
        content_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        type_frame = ttk.LabelFrame(content_frame, text=Strings.SELECT_TYPE)
        type_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.type_var = tk.StringVar(value=initial_item_type)
        
        ttk.Radiobutton(type_frame, text=Strings.TYPE_CHECKBOX, 
                       variable=self.type_var, value="item", command=self.on_type_change).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(type_frame, text=Strings.TYPE_NOTE, 
                       variable=self.type_var, value="note", command=self.on_type_change).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(type_frame, text=Strings.TYPE_HEADER, 
                       variable=self.type_var, value="header", command=self.on_type_change).pack(anchor=tk.W, padx=5, pady=2)
        
        self.priority_frame = ttk.LabelFrame(content_frame, text=Strings.SELECT_PRIORITY)
        
        self.priority_var = tk.StringVar(value=initial_priority)
        
        self.priority_none = ttk.Radiobutton(self.priority_frame, text=Strings.PRIORITY_NO, 
                       variable=self.priority_var, value="none")
        self.priority_medium = ttk.Radiobutton(self.priority_frame, text=Strings.PRIORITY_MEDIUM, 
                       variable=self.priority_var, value="medium")
        self.priority_high = ttk.Radiobutton(self.priority_frame, text=Strings.PRIORITY_HIGH, 
                       variable=self.priority_var, value="high")
        
        self.status_frame = ttk.LabelFrame(content_frame, text=Strings.SELECT_STATUS)
        
        self.status_var = tk.StringVar(value=initial_status)
        
        self.status_skip = ttk.Radiobutton(self.status_frame, text=Strings.CHECKBOX_SKIP, 
                       variable=self.status_var, value="skip")
        self.status_yes = ttk.Radiobutton(self.status_frame, text=Strings.CHECKBOX_YES, 
                       variable=self.status_var, value="yes")
        self.status_no = ttk.Radiobutton(self.status_frame, text=Strings.CHECKBOX_NO, 
                       variable=self.status_var, value="no")
        
        self.note_type_frame = ttk.LabelFrame(content_frame, text=Strings.SELECT_NOTE_TYPE)
        
        self.note_type_var = tk.StringVar(value=initial_note_type)
        
        self.note_error = ttk.Radiobutton(self.note_type_frame, text=Strings.NOTE_ERROR, 
                       variable=self.note_type_var, value="error")
        self.note_warning = ttk.Radiobutton(self.note_type_frame, text=Strings.NOTE_WARNING, 
                       variable=self.note_type_var, value="warning")
        self.note_comment = ttk.Radiobutton(self.note_type_frame, text=Strings.NOTE_COMMENT, 
                       variable=self.note_type_var, value="comment")
        
        text_frame = ttk.Frame(content_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        ttk.Label(text_frame, text=Strings.ENTER_TEXT).pack(anchor=tk.W)
        
        self.text = tk.Text(text_frame, height=3, width=40)
        self.text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        
        cleaned_text = initial_text
        if initial_item_type == 'item':
            if initial_text.startswith('❗❗ '):
                cleaned_text = initial_text[3:]
            elif initial_text.startswith('❗ '):
                cleaned_text = initial_text[2:]
        
        self.text.insert('1.0', cleaned_text)
        self.text.focus_set()
        
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(pady=(0, 10))
        
        ttk.Button(btn_frame, text="OK", command=self.ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel).pack(side=tk.LEFT, padx=5)
        
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        self.text.bind('<Return>', self.on_return_key)
        
        self.on_type_change()
        
        self.center_dialog(parent)
    
    def on_type_change(self):
        item_type = self.type_var.get()
        
        self.priority_frame.pack_forget()
        self.status_frame.pack_forget()
        self.note_type_frame.pack_forget()
        
        if item_type == 'item':
            self.priority_frame.pack(fill=tk.X, pady=(5, 5))
            self.status_frame.pack(fill=tk.X, pady=(5, 5))
            
            self.priority_none.pack(anchor=tk.W, padx=5, pady=2)
            self.priority_medium.pack(anchor=tk.W, padx=5, pady=2)
            self.priority_high.pack(anchor=tk.W, padx=5, pady=2)
            
            self.status_skip.pack(anchor=tk.W, padx=5, pady=2)
            self.status_yes.pack(anchor=tk.W, padx=5, pady=2)
            self.status_no.pack(anchor=tk.W, padx=5, pady=2)
        
        elif item_type == 'note':
            self.note_type_frame.pack(fill=tk.X, pady=(5, 5))
            
            self.note_error.pack(anchor=tk.W, padx=5, pady=2)
            self.note_warning.pack(anchor=tk.W, padx=5, pady=2)
            self.note_comment.pack(anchor=tk.W, padx=5, pady=2)
    
    def on_return_key(self, event):
        if not event.state & 0x4:
            self.ok()
            return "break"
        return None
    
    def center_dialog(self, parent):
        self.dialog.update_idletasks()
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def ok(self):
        self.result_text = self.text.get('1.0', 'end-1c').strip()
        self.result_item_type = self.type_var.get()
        if self.result_item_type == 'item':
            self.result_priority = self.priority_var.get()
            self.result_status = self.status_var.get()
        elif self.result_item_type == 'note':
            self.result_note_type = self.note_type_var.get()
        self.dialog.destroy()
    
    def cancel(self):
        self.dialog.destroy()
    
    def show(self):
        self.dialog.wait_window()
        return self.result_text, self.result_item_type, self.result_priority, self.result_status, self.result_note_type

class CustomCheckbox(tk.Canvas):
    def __init__(self, parent, command=None, **kwargs):
        super().__init__(parent, width=24, height=24, highlightthickness=0, **kwargs)
        self.command = command
        self.status = 'skip'
        self.original_bg = '#666666'
        self.bind('<Button-1>', self.on_click)
        self.draw_checkbox()
    
    def draw_checkbox(self):
        self.delete("all")
        
        if self.status == 'yes':
            self.create_text(12, 12, text="✔️", font=('TkDefaultFont', 12))
            bg_color = '#4CAF50'
        elif self.status == 'no':
            self.create_text(12, 12, text="❌", font=('TkDefaultFont', 12))
            bg_color = '#f44336'
        else:
            self.create_text(12, 12, text="❔", font=('TkDefaultFont', 12))
            bg_color = '#666666'
        
        self.original_bg = bg_color
        self.configure(bg=bg_color)
    
    def on_click(self, event):
        old_status = self.status
        
        if self.status == 'skip':
            self.status = 'yes'
        elif self.status == 'yes':
            self.status = 'no'
        else:
            self.status = 'skip'
        
        self.draw_checkbox()
        
        if self.command:
            self.command(old_status, event)
        return "break"
    
    def get(self):
        return self.status
    
    def set(self, status):
        if status in ['skip', 'yes', 'no']:
            self.status = status
            self.draw_checkbox()
    
    def reset_bg_color(self):
        self.draw_checkbox()

class View:
    def __init__(self, root):
        self.root = root
        self.root.title("Checklist Runner")
        
        self.setup_geometry()
        self.create_widgets()
        
    def setup_geometry(self):
        self.root.geometry("430x600")
        self.root.minsize(430, 420)
        self.root.maxsize(430, 999)
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.create_group_row(main_frame)
        self.create_checklist_row(main_frame)
        self.create_checklist_area(main_frame)
        self.create_control_buttons(main_frame)
        
    def create_group_row(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=(0, 2))
        
        frame.columnconfigure(1, weight=1)
        
        ttk.Label(frame, text="Group:").grid(row=0, column=0, padx=(0, 5), sticky=tk.W)
        
        self.group_combo = ttk.Combobox(frame, state="readonly")
        self.group_combo.grid(row=0, column=1, padx=(0, 5), sticky=tk.EW)
        
        self.add_group_btn = ttk.Button(frame, text=Strings.ADD_GROUP, width=3)
        self.add_group_btn.grid(row=0, column=2, padx=(0, 0))
    
    def create_checklist_row(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=(0, 5))
        
        frame.columnconfigure(1, weight=1)
        
        ttk.Label(frame, text="Checklist:").grid(row=0, column=0, padx=(0, 5), sticky=tk.W)
        
        self.checklist_combo = ttk.Combobox(frame, state="readonly")
        self.checklist_combo.grid(row=0, column=1, padx=(0, 5), sticky=tk.EW)
        
        self.add_checklist_btn = ttk.Button(frame, text=Strings.ADD_CHECKLIST, width=3)
        self.add_checklist_btn.grid(row=0, column=2, padx=(0, 0))
    
    def create_checklist_area(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        self.canvas = tk.Canvas(frame, bg='white', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas.bind('<Configure>', self.on_canvas_configure)
        
        self.items_frame = tk.Frame(self.scrollable_frame, bg='white')
        self.items_frame.pack(fill=tk.BOTH, expand=True)
        
    def on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def create_control_buttons(self, parent):
        style = ttk.Style()
        style.configure('Icon.TButton', padding=(2, 2), width=3, font=('Segoe UI', 11))
        style.configure('Accent.TButton', padding=(2, 2), width=3, font=('Segoe UI', 11))
        
        button_container = ttk.Frame(parent)
        button_container.pack(fill=tk.X, pady=(2, 0))
        
        self.add_btn = ttk.Button(button_container, text=Strings.ADD_ITEM, style='Icon.TButton', width=3)
        self.add_btn.pack(side=tk.LEFT, padx=1)
        
        self.edit_btn = ttk.Button(button_container, text=Strings.EDIT, style='Icon.TButton', width=3)
        self.edit_btn.pack(side=tk.LEFT, padx=1)
        
        self.delete_btn = ttk.Button(button_container, text=Strings.DELETE, style='Icon.TButton', width=3)
        self.delete_btn.pack(side=tk.LEFT, padx=1)
        
        self.move_up_btn = ttk.Button(button_container, text=Strings.MOVE_UP, style='Icon.TButton', width=3)
        self.move_up_btn.pack(side=tk.LEFT, padx=1)
        
        self.move_down_btn = ttk.Button(button_container, text=Strings.MOVE_DOWN, style='Icon.TButton', width=3)
        self.move_down_btn.pack(side=tk.LEFT, padx=1)
        
        self.move_top_btn = ttk.Button(button_container, text=Strings.MOVE_TOP, style='Icon.TButton', width=3)
        self.move_top_btn.pack(side=tk.LEFT, padx=1)
        
        self.move_bottom_btn = ttk.Button(button_container, text=Strings.MOVE_BOTTOM, style='Icon.TButton', width=3)
        self.move_bottom_btn.pack(side=tk.LEFT, padx=1)
        
        self.del_notes_btn = ttk.Button(button_container, text="📝", style='Icon.TButton', width=3)
        self.del_notes_btn.pack(side=tk.LEFT, padx=1)
        
        self.unselect_all_btn = ttk.Button(button_container, text=Strings.UNSELECT_ALL, style='Icon.TButton', width=3)
        self.unselect_all_btn.pack(side=tk.LEFT, padx=1)
        
        self.to_html_btn = ttk.Button(button_container, text=Strings.TO_HTML, style='Icon.TButton', width=3)
        self.to_html_btn.pack(side=tk.LEFT, padx=1)
        
        self.pin_btn = ttk.Button(button_container, text=Strings.PIN, style='Icon.TButton', width=3)
        self.pin_btn.pack(side=tk.LEFT, padx=1)

class Controller:
    def __init__(self, root):
        self.model = Model()
        self.view = View(root)
        self.selected_indices = []
        self.last_selected_index = None
        self.shift_start_index = None
        self.item_widgets = []
        self.item_labels = []
        self.item_checks = []
        self.item_priority_labels = []
        
        self.setup_bindings()
        self.load_initial_data()
        self.update_buttons_state()
        self.update_pin_button_state()
        
        self.root = root
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.load_window_settings()
        
    def setup_bindings(self):
        self.view.group_combo.bind('<<ComboboxSelected>>', self.on_group_selected)
        self.view.checklist_combo.bind('<<ComboboxSelected>>', self.on_checklist_selected)
        
        self.view.add_group_btn.config(command=self.add_group)
        self.view.add_checklist_btn.config(command=self.add_checklist)
        
        self.view.add_btn.config(command=self.add_item)
        self.view.edit_btn.config(command=self.edit_item)
        self.view.delete_btn.config(command=self.delete_item)
        
        self.view.move_up_btn.config(command=lambda: self.move_items(-1))
        self.view.move_down_btn.config(command=lambda: self.move_items(1))
        self.view.move_top_btn.config(command=lambda: self.move_items('top'))
        self.view.move_bottom_btn.config(command=lambda: self.move_items('bottom'))
        
        self.view.del_notes_btn.config(command=self.delete_notes)
        self.view.unselect_all_btn.config(command=self.unselect_all)
        self.view.to_html_btn.config(command=self.export_to_html)
        self.view.pin_btn.config(command=self.toggle_pin)
        
        self.view.root.bind('<Return>', lambda e: self.add_item())
        self.view.root.bind('<Control-Return>', lambda e: self.edit_item())
        self.view.root.bind('<Delete>', lambda e: self.delete_item())
        self.view.root.bind('<space>', lambda e: self.toggle_selected())
        self.view.root.bind('<Up>', lambda e: self.move_selection(-1, e.state))
        self.view.root.bind('<Down>', lambda e: self.move_selection(1, e.state))
        self.view.root.bind('<Alt-Up>', lambda e: self.move_items('top'))
        self.view.root.bind('<Alt-Down>', lambda e: self.move_items('bottom'))
        self.view.root.bind('<Left>', lambda e: self.clear_selection())
        self.view.root.bind('<Right>', lambda e: self.clear_selection())
        
        self.view.canvas.bind('<Enter>', self.bind_mousewheel)
        self.view.canvas.bind('<Leave>', self.unbind_mousewheel)
        self.view.canvas.bind('<Button-1>', lambda e: self.view.canvas.focus_set())
        
    def bind_mousewheel(self, event=None):
        self.view.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        self.view.canvas.bind_all("<Button-4>", self.on_mousewheel_linux)
        self.view.canvas.bind_all("<Button-5>", self.on_mousewheel_linux)
        
    def unbind_mousewheel(self, event=None):
        self.view.canvas.unbind_all("<MouseWheel>")
        self.view.canvas.unbind_all("<Button-4>")
        self.view.canvas.unbind_all("<Button-5>")
        
    def on_mousewheel(self, event):
        if self.view.scrollbar.get() != (0.0, 1.0):
            self.view.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def on_mousewheel_linux(self, event):
        if self.view.scrollbar.get() != (0.0, 1.0):
            if event.num == 4:
                self.view.canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                self.view.canvas.yview_scroll(1, "units")
    
    def load_initial_data(self):
        groups = self.model.get_groups()
        self.view.group_combo['values'] = groups
        
        if self.model.current_group in groups:
            self.view.group_combo.set(self.model.current_group)
        else:
            self.view.group_combo.set(Strings.NO_GROUP)
            self.model.current_group = Strings.NO_GROUP
        
        self.load_checklists()
    
    def load_checklists(self):
        checklists = self.model.get_checklists()
        self.view.checklist_combo['values'] = checklists
        
        if checklists:
            if self.model.current_checklist in checklists:
                self.view.checklist_combo.set(self.model.current_checklist)
                self.model.load_checklist()
                self.display_items()
                self.view.canvas.yview_moveto(0)
            else:
                self.view.checklist_combo.set(checklists[0])
                self.model.current_checklist = checklists[0]
                self.model.load_checklist()
                self.display_items()
                self.view.canvas.yview_moveto(0)
        else:
            self.view.checklist_combo.set('')
            self.model.current_checklist = ''
            self.clear_items_display()
        
        self.view.canvas.focus_set()
    
    def display_items(self):
        for widget in self.view.items_frame.winfo_children():
            widget.destroy()
        
        self.item_widgets.clear()
        self.item_labels.clear()
        self.item_checks.clear()
        self.item_priority_labels.clear()
        
        for idx, item in enumerate(self.model.items):
            self.create_item_widget(idx, item)
        
        self.update_buttons_state()
    
    def create_item_widget(self, idx, item):
        frame = tk.Frame(self.view.items_frame, bg='white', highlightthickness=0)
        frame.pack(fill=tk.X, pady=1)
        frame.index = idx
        self.item_widgets.append(frame)
        
        if item['type'] == 'header':
            spacer = tk.Label(frame, bg='white', width=2)
            spacer.pack(side=tk.LEFT, padx=(5, 0))
            
            label = tk.Label(frame, text=item['text'], font=('TkDefaultFont', 12, 'bold underline'), 
                           bg='white', fg='black', anchor='w')
            label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
            
            for widget in [frame, label, spacer]:
                widget.bind('<Button-1>', lambda e, i=idx: self.select_item_multiple(i, e))
                widget.bind('<Double-Button-1>', lambda e, i=idx: self.edit_item(i))
            
            self.item_labels.append(label)
            self.item_checks.append(None)
            self.item_priority_labels.append(spacer)
            
        elif item['type'] == 'note':
            note_type = item.get('note_type', 'error')
            
            spacer = tk.Label(frame, bg='white', width=7)
            spacer.pack(side=tk.LEFT, padx=(5, 0))
            
            color = 'red'
            if note_type == 'warning':
                color = 'orange'
            elif note_type == 'comment':
                color = 'gray'
            
            label = tk.Label(frame, text=item['text'], bg='white', fg=color,
                           wraplength=350, justify=tk.LEFT, anchor='w')
            label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
            
            for widget in [frame, label, spacer]:
                widget.bind('<Button-1>', lambda e, i=idx: self.select_item_multiple(i, e))
                widget.bind('<Double-Button-1>', lambda e, i=idx: self.edit_item(i))
            
            self.item_labels.append(label)
            self.item_checks.append(None)
            self.item_priority_labels.append(spacer)
            
        else:
            priority = item.get('priority', 'none')
            priority_label = tk.Label(frame, bg='white', font=('TkDefaultFont', 12), width=2)
            
            if priority == 'high':
                priority_label.config(text='❗❗')
            elif priority == 'medium':
                priority_label.config(text='❗')
            else:
                priority_label.config(text='  ')
            
            priority_label.pack(side=tk.LEFT, padx=(5, 2))
            
            status = item.get('status', 'skip')
            check = CustomCheckbox(frame, command=lambda old_status, evt, i=idx: self.on_checkbox_click(old_status, evt, i))
            check.set(status)
            check.pack(side=tk.LEFT, padx=2)
            
            text = item['text']
            label = tk.Label(frame, text=text, bg='white', wraplength=350, 
                           justify=tk.LEFT, anchor='w')
            label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))
            
            for widget in [frame, label, priority_label]:
                widget.bind('<Button-1>', lambda e, i=idx: self.select_item_multiple(i, e))
            
            for widget in [frame, label, priority_label]:
                widget.bind('<Double-Button-1>', lambda e, i=idx: self.edit_item(i))
            
            self.item_labels.append(label)
            self.item_checks.append(check)
            self.item_priority_labels.append(priority_label)
    
    def on_checkbox_click(self, old_status, event, idx):
        if event.state & 0x4:
            self.select_item_multiple(idx, event)
            return
        
        if old_status == 'skip':
            new_status = 'yes'
        elif old_status == 'yes':
            new_status = 'no'
        else:
            new_status = 'skip'
        
        self.model.set_item_status(idx, new_status)
        
        if idx in self.selected_indices:
            self.highlight_item(idx)
    
    def update_item_checkstate(self, idx):
        if 0 <= idx < len(self.item_checks) and self.item_checks[idx] is not None:
            status = self.model.items[idx].get('status', 'skip')
            self.item_checks[idx].set(status)
    
    def select_item_multiple(self, idx, event=None):
        if not (event and event.state & 0x1):
            if hasattr(self, 'shift_anchor_index'):
                delattr(self, 'shift_anchor_index')
            if hasattr(self, 'shift_cursor_index'):
                delattr(self, 'shift_cursor_index')
        
        if event and event.state & 0x4:
            if idx in self.selected_indices:
                self.selected_indices.remove(idx)
            else:
                self.selected_indices.append(idx)
                self.shift_anchor_index = idx
                self.shift_cursor_index = idx
        elif event and event.state & 0x1:
            if not self.selected_indices:
                self.selected_indices = [idx]
                self.shift_anchor_index = idx
                self.shift_cursor_index = idx
            else:
                last_idx = self.selected_indices[-1]
                start = min(last_idx, idx)
                end = max(last_idx, idx)
                self.selected_indices = list(range(start, end + 1))
                self.shift_anchor_index = last_idx
                self.shift_cursor_index = idx
        else:
            self.selected_indices = [idx]
            self.shift_anchor_index = idx
            self.shift_cursor_index = idx
        
        self.last_selected_index = idx
        
        self.update_selection_highlight()
        
        self.view.group_combo.selection_clear()
        self.view.checklist_combo.selection_clear()
        self.update_buttons_state()
        self.view.canvas.focus_set()
        
        self.ensure_item_visible(idx)
            
    
    def update_selection_highlight(self):
        self.clear_selection_highlight()
        
        for idx in self.selected_indices:
            self.highlight_item(idx)
    
    def highlight_item(self, idx):
        if 0 <= idx < len(self.item_widgets):
            widget = self.item_widgets[idx]
            widget.configure(bg='light blue')
            
            if self.item_labels[idx]:
                self.item_labels[idx].configure(bg='light blue')
            
            if self.item_checks[idx]:
                self.item_checks[idx].reset_bg_color()
            
            if self.item_priority_labels[idx]:
                self.item_priority_labels[idx].configure(bg='light blue')
    
    def ensure_item_visible(self, idx):
        if 0 <= idx < len(self.item_widgets):
            widget = self.item_widgets[idx]
            widget.update_idletasks()
            
            widget_top = widget.winfo_y()
            widget_bottom = widget_top + widget.winfo_height()
            frame_height = self.view.items_frame.winfo_height()
            
            canvas_yview = self.view.canvas.yview()
            visible_top = canvas_yview[0] * frame_height
            visible_bottom = canvas_yview[1] * frame_height
            
            if widget_top < visible_top:
                self.view.canvas.yview_moveto(widget_top / frame_height)
            elif widget_bottom > visible_bottom:
                self.view.canvas.yview_moveto((widget_bottom - self.view.canvas.winfo_height()) / frame_height)
    
    def clear_selection_highlight(self):
        for idx, widget in enumerate(self.item_widgets):
            widget.configure(bg='white')
            
            if self.item_labels[idx]:
                self.item_labels[idx].configure(bg='white')
            
            if self.item_checks[idx]:
                self.item_checks[idx].reset_bg_color()
            
            if self.item_priority_labels[idx]:
                self.item_priority_labels[idx].configure(bg='white')
    
    def clear_selection(self):
        self.clear_selection_highlight()
        self.selected_indices = []
        self.shift_start_index = None
        self.view.group_combo.selection_clear()
        self.view.checklist_combo.selection_clear()
        self.update_buttons_state()
    
    def clear_items_display(self):
        for widget in self.view.items_frame.winfo_children():
            widget.destroy()
        self.item_widgets.clear()
        self.item_labels.clear()
        self.item_checks.clear()
        self.item_priority_labels.clear()
        self.clear_selection()
    
    def on_group_selected(self, event):
        self.model.current_group = self.view.group_combo.get()
        self.load_checklists()
        self.clear_selection()
    
    def on_checklist_selected(self, event):
        self.model.current_checklist = self.view.checklist_combo.get()
        self.model.load_checklist()
        self.display_items()
        self.clear_selection()
        self.view.canvas.focus_set()
        self.view.canvas.yview_moveto(0)
    
    def add_group(self):
        dialog = CenteredDialog(self.view.root, Strings.NEW_GROUP_TITLE, Strings.ENTER_NAME)
        name = dialog.show()
        
        if name and name.strip():
            if self.model.create_group(name.strip()):
                groups = self.model.get_groups()
                self.view.group_combo['values'] = groups
                self.view.group_combo.set(name.strip())
                self.on_group_selected(None)
            else:
                messagebox.showerror(Strings.ERROR, Strings.GROUP_EXISTS)
    
    def add_checklist(self):
        dialog = CenteredDialog(self.view.root, Strings.NEW_CHECKLIST_TITLE, Strings.ENTER_NAME)
        name = dialog.show()
        
        if name and name.strip():
            if self.model.create_checklist(name.strip()):
                self.model.current_checklist = name.strip()
                self.load_checklists()
                self.view.checklist_combo.set(name.strip())
                self.clear_selection()
            else:
                messagebox.showerror(Strings.ERROR, Strings.CHECKLIST_EXISTS)
    
    def add_item(self, index=None):
        if index is None and self.selected_indices:
            index = self.selected_indices[-1]
        elif index is None:
            index = len(self.model.items) - 1 if self.model.items else None
        
        dialog = ItemDialog(self.view.root, Strings.NEW_ITEM_TITLE)
        text, item_type, priority, status, note_type = dialog.show()
        
        if text and text.strip():
            new_index = self.model.add_item(index, text.strip(), item_type, priority, status, note_type)
            self.display_items()
            self.selected_indices = [new_index]
            self.update_selection_highlight()
    
    def edit_item(self, index=None):
        if index is None and self.selected_indices:
            index = self.selected_indices[0]
        
        if index is None or index >= len(self.model.items):
            return
        
        item = self.model.items[index]
        
        item_type = item['type']
        
        if 'status' in item and item_type not in ['header', 'note']:
            item_type = 'item'
        
        dialog = ItemDialog(self.view.root, Strings.EDIT_ITEM_TITLE, 
                          item['text'], item_type, 
                          item.get('priority', 'none'), item.get('status', 'skip'),
                          item.get('note_type', 'error'))
        text, new_item_type, priority, status, note_type = dialog.show()
        
        if text and text.strip():
            self.model.edit_item(index, text.strip(), new_item_type, priority, status, note_type)
            self.display_items()
            self.selected_indices = [index]
            self.update_selection_highlight()
    
    def delete_item(self, index=None):
        if not self.selected_indices:
            if index is not None:
                indices_to_delete = [index]
            else:
                return
        else:
            indices_to_delete = sorted(self.selected_indices, reverse=True)
        
        if not indices_to_delete:
            return
        
        if len(indices_to_delete) == 1:
            msg = Strings.DELETE_ITEM
        else:
            msg = f"Delete {len(indices_to_delete)} selected items?"
        
        if messagebox.askyesno(Strings.CONFIRM_DELETE, msg):
            for idx in indices_to_delete:
                self.model.delete_item(idx)
            
            self.display_items()
            
            if self.model.items:
                first_deleted = indices_to_delete[-1]
                if first_deleted < len(self.model.items):
                    new_index = first_deleted
                else:
                    new_index = len(self.model.items) - 1
                self.selected_indices = [new_index]
                self.update_selection_highlight()
            else:
                self.clear_selection()
    
    def delete_notes(self):
        dialog = DeleteNotesDialog(self.view.root, Strings.DELETE_NOTES_TITLE, Strings.DELETE_NOTES_PROMPT)
        selection = dialog.show()
        
        if selection:
            count = self.model.delete_notes_by_type(selection)
            if count > 0:
                self.display_items()
                messagebox.showinfo("Deleted", f"{count} note(s) deleted successfully!")
    
    def move_items(self, direction):
        if not self.selected_indices:
            return
        
        success = False
        
        if direction == 'top':
            success = self.model.move_multiple_to_top(self.selected_indices)
            if success:
                self.display_items()
                count = len(self.selected_indices)
                self.selected_indices = list(range(count))
                self.update_selection_highlight()
        elif direction == 'bottom':
            success = self.model.move_multiple_to_bottom(self.selected_indices)
            if success:
                self.display_items()
                count = len(self.selected_indices)
                total = len(self.model.items)
                self.selected_indices = list(range(total - count, total))
                self.update_selection_highlight()
        elif direction in [-1, 1]:
            success = self.model.move_multiple_items(self.selected_indices, direction)
            if success:
                self.display_items()
                if direction == -1:
                    self.selected_indices = [i - 1 for i in self.selected_indices]
                else:
                    self.selected_indices = [i + 1 for i in self.selected_indices]
                self.update_selection_highlight()
        
        if success:
            self.update_buttons_state()
    
    def move_selection(self, direction, state):
        if not self.model.items:
            return
        
        if state & 0x20000:
            if direction == -1:
                self.move_items('top')
            elif direction == 1:
                self.move_items('bottom')
            return
        
        if state & 0x4:
            self.move_items(direction)
            return
        
        if not self.selected_indices:
            if direction > 0:
                self.selected_indices = [0]
            else:
                self.selected_indices = [len(self.model.items) - 1]
            self.update_selection_highlight()
            self.ensure_item_visible(self.selected_indices[0])
            self.update_buttons_state()
            return
        
        if state & 0x1:
            if not hasattr(self, 'shift_anchor_index'):
                self.shift_anchor_index = self.selected_indices[-1]
            
            if not hasattr(self, 'shift_cursor_index'):
                self.shift_cursor_index = self.shift_anchor_index
            
            new_cursor = self.shift_cursor_index + direction
            
            if new_cursor < 0:
                new_cursor = 0
            if new_cursor >= len(self.model.items):
                new_cursor = len(self.model.items) - 1
            
            self.shift_cursor_index = new_cursor
            
            start = min(self.shift_anchor_index, self.shift_cursor_index)
            end = max(self.shift_anchor_index, self.shift_cursor_index)
            
            self.selected_indices = list(range(start, end + 1))
            self.update_selection_highlight()
            self.ensure_item_visible(new_cursor)
        else:
            if hasattr(self, 'shift_anchor_index'):
                delattr(self, 'shift_anchor_index')
            if hasattr(self, 'shift_cursor_index'):
                delattr(self, 'shift_cursor_index')
            
            last_idx = self.selected_indices[-1]
            new_idx = last_idx + direction
            
            if 0 <= new_idx < len(self.model.items):
                self.selected_indices = [new_idx]
                self.update_selection_highlight()
                self.ensure_item_visible(new_idx)
        
        self.update_buttons_state()    
        
    def toggle_selected(self):
        if not self.selected_indices:
            return
        
        for idx in self.selected_indices:
            if idx < len(self.model.items) and self.model.items[idx]['type'] == 'item':
                current_status = self.model.items[idx].get('status', 'skip')
                
                if current_status == 'skip':
                    new_status = 'yes'
                elif current_status == 'yes':
                    new_status = 'no'
                else:
                    new_status = 'skip'
                
                self.model.set_item_status(idx, new_status)
                self.update_item_checkstate(idx)
        
        self.update_selection_highlight()
    
    def unselect_all(self):
        self.model.unselect_all()
        for idx, item in enumerate(self.model.items):
            if item['type'] == 'item':
                self.update_item_checkstate(idx)
        self.clear_selection()
    
    def export_to_html(self):
        if not self.model.current_checklist:
            messagebox.showwarning("Warning", "No checklist selected!")
            return
        
        default_filename = f"{self.model.current_checklist}.html"
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
            initialfile=default_filename,
            title="Save HTML as"
        )
        
        if file_path:
            if self.model.export_to_html(file_path):
                messagebox.showinfo(Strings.HTML_SAVED, Strings.HTML_SAVED_MSG)
            else:
                messagebox.showerror(Strings.ERROR, "Failed to save HTML file!")
    
    def toggle_pin(self):
        self.model.pinned = not self.model.pinned
        
        self.view.root.attributes('-topmost', self.model.pinned)
        
        self.update_pin_button_state()
        
        self.model.save_settings()
    
    def update_pin_button_state(self):
        if self.model.pinned:
            self.view.pin_btn.configure(style='Accent.TButton')
        else:
            self.view.pin_btn.configure(style='Icon.TButton')
    
    def update_buttons_state(self):
        has_items = len(self.model.items) > 0
        has_selection = len(self.selected_indices) > 0
        has_checklist = bool(self.model.current_checklist)
        
        single_selection = len(self.selected_indices) == 1
        
        self.view.edit_btn.state(['!disabled' if single_selection else 'disabled'])
        self.view.delete_btn.state(['!disabled' if has_selection else 'disabled'])
        
        self.view.move_up_btn.state(['!disabled' if has_selection else 'disabled'])
        self.view.move_down_btn.state(['!disabled' if has_selection else 'disabled'])
        self.view.move_top_btn.state(['!disabled' if has_selection else 'disabled'])
        self.view.move_bottom_btn.state(['!disabled' if has_selection else 'disabled'])
        
        self.view.del_notes_btn.state(['!disabled' if has_checklist else 'disabled'])
        self.view.unselect_all_btn.state(['!disabled' if has_items else 'disabled'])
        self.view.to_html_btn.state(['!disabled' if has_checklist else 'disabled'])
        
        self.view.pin_btn.state(['!disabled'])
    
    def load_window_settings(self):
        if 'window_geometry' in self.model.settings:
            self.view.root.geometry(self.model.settings['window_geometry'])
        
        if 'window_position' in self.model.settings:
            self.view.root.geometry(f"+{self.model.settings['window_position'][0]}+{self.model.settings['window_position'][1]}")
        
        if self.model.pinned:
            self.view.root.attributes('-topmost', True)
            self.update_pin_button_state()
    
    def save_window_settings(self):
        self.model.settings['window_geometry'] = self.view.root.geometry()
        self.model.settings['window_position'] = (self.view.root.winfo_x(), self.view.root.winfo_y())
        self.model.save_settings()
    
    def on_closing(self):
        self.save_window_settings()
        self.view.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    
    app = Controller(root)
    root.mainloop()