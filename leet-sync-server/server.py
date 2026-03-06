import os
import re
import traceback
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from git import Repo

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION (UPDATED FOR YOUR PATHS) ---
# Note: The 'r' before the string handles Windows backslashes automatically
REPO_PATH = r"H:\LeetCode-Sync-System\daily-dsa"
README_PATH = os.path.join(REPO_PATH, "README.md")
PROFILE_URL = "https://leetcode.com/u/Uma-Aditya/"

# --- MASTER LANGUAGE MAP ---
EXT_MAP = {
    "python": ".py", "python3": ".py", "java": ".java", "cpp": ".cpp", "c++": ".cpp",
    "c": ".c", "c#": ".cs", "csharp": ".cs", "javascript": ".js", "typescript": ".ts",
    "php": ".php", "swift": ".swift", "kotlin": ".kt", "dart": ".dart", "golang": ".go", 
    "go": ".go", "ruby": ".rb", "scala": ".scala", "rust": ".rs", "mysql": ".sql", 
    "mssql": ".sql", "oraclesql": ".sql"
}

def update_readme():
    """Regenerates the README table automatically."""
    header = (
        f"# 🚀 Uma-Aditya's LeetCode Journey\n\n"
        f"![LeetCode Stats](https://leetcard.jacoblin.cool/Uma-Aditya?theme=dark&font=Syne%20Mono&ext=heatmap)\n\n"
        f"Welcome to my automated coding portfolio! 🤖\n"
        f"This repository tracks my daily progress on LeetCode, automatically synced via my local server.\n\n"
        f"## 📊 Progress Log\n\n"
        f"| # | Problem | Difficulty | Language | Solved Date |\n"
        f"|:---:|:---|:---:|:---:|:---:|\n"
    )
    rows = []
    
    # Get all files, sort by modification time (newest first)
    try:
        files = [f for f in os.listdir(REPO_PATH) if os.path.isfile(os.path.join(REPO_PATH, f))]
        files.sort(key=lambda x: os.path.getmtime(os.path.join(REPO_PATH, x)), reverse=True)
        
        count = len(files)
        for filename in files:
            if filename.lower() == "readme.md" or filename.startswith("."): continue
            
            # Format: two_sum.java -> Two Sum
            name_part = filename.rsplit('.', 1)[0].replace('_', ' ').title()
            ext = filename.rsplit('.', 1)[1] if '.' in filename else "txt"
            date_str = datetime.fromtimestamp(os.path.getmtime(os.path.join(REPO_PATH, filename))).strftime('%Y-%m-%d')
            
            # extract difficulty from file content if possible
            difficulty = "Unknown"
            try:
                with open(os.path.join(REPO_PATH, filename), 'r', encoding='utf-8') as f_read:
                    content = f_read.read()
                    # Look for "Difficulty: Hard" or similar
                    diff_match = re.search(r'Difficulty:\s*(\w+)', content)
                    if diff_match:
                        difficulty = diff_match.group(1)
            except:
                pass

            # Badge generation for difficulty
            diff_badge = f"![{difficulty}](https://img.shields.io/badge/-{difficulty}-gray)"
            if difficulty.lower() == "easy": diff_badge = f"![Easy](https://img.shields.io/badge/-Easy-brightgreen)"
            elif difficulty.lower() == "medium": diff_badge = f"![Medium](https://img.shields.io/badge/-Medium-orange)"
            elif difficulty.lower() == "hard": diff_badge = f"![Hard](https://img.shields.io/badge/-Hard-red)"

            rows.append(f"| {count} | [{name_part}](./{filename}) | {diff_badge} | `{ext}` | {date_str} |")
            count -= 1

        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(header + "\n".join(rows))
            
    except Exception as e:
        print(f"Warning: Could not update README. {e}")

@app.route('/sync', methods=['POST'])
def sync_code():
    try:
        data = request.json
        
        title = data.get('title', 'Untitled')
        code = data.get('code', '')
        # Normalize language string
        raw_lang = data.get('lang', 'txt').lower()
        raw_lang = raw_lang.replace(" ", "").lower()
        
        # Handle specific LeetCode variants
        if "c++" in raw_lang: raw_lang = "cpp"
        if "c#" in raw_lang: raw_lang = "csharp"
        if "python" in raw_lang: raw_lang = "python3"
        if "sql" in raw_lang: raw_lang = "mysql"
        if "javascript" in raw_lang: raw_lang = "javascript"
        if "typescript" in raw_lang: raw_lang = "typescript"
        if "java" in raw_lang and "script" not in raw_lang: raw_lang = "java"
        
        stats = data.get('stats', '')
        difficulty = data.get('difficulty', 'Unknown')
        problem_url = data.get('url', '')

        # 1. Determine Extension
        ext = EXT_MAP.get(raw_lang, ".txt")
        filename = title.lower().replace(" ", "_") + ext
        file_path = os.path.join(REPO_PATH, filename)

        # 2. Comment Header Logic
        c_style = [".java", ".c", ".cpp", ".cs", ".js", ".ts", ".go", ".rs", ".swift", ".kt", ".dart", ".scala"]
        sql_style = [".sql"]
        
        # Extract ID from title
        problem_id = ""
        problem_name = title
        match = re.match(r'^(\d+)\.\s*(.*)', title)
        if match:
            problem_id = match.group(1)
            problem_name = match.group(2)
            
        formatted_title = f"{problem_name} (LeetCode {problem_id})" if problem_id else title

        if ext in c_style:
            header_block = (
                f"/*\n"
                f" * Problem: {formatted_title}\n"
                f" * Difficulty: {difficulty}\n"
                f" * Stats: {stats}\n"
                f" * Time Complexity: O(N)  // Replace with actual\n"
                f" * Space Complexity: O(1) // Replace with actual\n"
                f" */\n\n"
            )
        elif ext in sql_style:
            header_block = (
                f"/*\n"
                f"  Problem: {formatted_title}\n"
                f"  Difficulty: {difficulty}\n"
                f"  Stats: {stats}\n"
                f"*/\n\n"
            )
        else:
            if ext == ".py":
                 header_block = (
                    f"'''\n"
                    f"Problem: {formatted_title}\n"
                    f"Difficulty: {difficulty}\n"
                    f"Stats: {stats}\n"
                    f"Time Complexity: O(N)\n"
                    f"Space Complexity: O(1)\n"
                    f"'''\n\n"
                )
            else:
                header_block = (
                    f"# Problem: {formatted_title}\n"
                    f"# Difficulty: {difficulty}\n"
                    f"# Stats: {stats}\n"
                    f"# Link: {problem_url}\n\n"
                )
        
        # 3. Write File
        with open(file_path, "w", encoding='utf-8') as f:
            f.write(header_block + code)
        
        update_readme()

        # 4. Git Push - USING DIRECT COMMANDS
        repo = Repo(REPO_PATH)
        repo.git.add(all=True)
        if repo.is_dirty():
            repo.index.commit(f"Solved: {title} ({raw_lang})")
            try:
                print("Pulling latest changes...")
                repo.git.pull("--rebase")
            except Exception as e:
                print(f"Warning during pull: {e}")
            
            try:
                repo.git.push()
                return jsonify({"status": "success", "msg": f"Synced {filename} to GitHub!"}), 200
            except Exception as e:
                print(f"Warning during push: {e}")
                return jsonify({"status": "success", "msg": f"Saved {filename} locally (Git push failed: {str(e)})"}), 200
        else:
            return jsonify({"status": "skipped", "msg": "No changes detected"}), 200

    except Exception as e:
        print("!!! ERROR OCCURRED !!!")
        traceback.print_exc()
        return jsonify({"status": "error", "msg": str(e)}), 500

if __name__ == '__main__':
    print(f"🚀 Monitoring {REPO_PATH}...")
    # Update README on startup
    try:
        update_readme()
        print("✅ README updated.")
    except Exception as e:
        print(f"⚠️ Could not update README on startup: {e}")
        
    app.run(port=5000)