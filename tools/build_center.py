import os
import json
import datetime

# Configuration
ROOT_DIR = "."
OUTPUT_FILE = "index.html"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>KO Game Center | 小朋友的游戏基地</title>
    <link rel="stylesheet" href="common/ko_core.css">
    <script src="common/ko_core.js"></script>
    <style>
        :root {
            --bg-color: #0f0f1a;
            --card-bg: #1a1a2e;
            --primary: #e94560;
            --secondary: #0f3460;
            --text-main: #ffffff;
            --text-sub: #a0a0a0;
            --font-main: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }
        
        body {
            background-color: var(--bg-color);
            color: var(--text-main);
            font-family: var(--font-main);
            padding-bottom: 50px;
        }

        /* Header */
        header {
            background: linear-gradient(180deg, rgba(22,33,62,0.8) 0%, rgba(15,15,26,0) 100%);
            padding: 40px 20px;
            text-align: center;
            margin-bottom: 30px;
        }
        
        h1 {
            font-size: 3.5rem;
            text-transform: uppercase;
            letter-spacing: 4px;
            color: var(--primary);
            text-shadow: 0 0 20px rgba(233, 69, 96, 0.6);
            margin-bottom: 10px;
            font-weight: 900;
        }
        
        .subtitle {
            color: var(--text-sub);
            font-size: 1.2rem;
            max-width: 600px;
            margin: 0 auto;
        }

        /* Filter Bar */
        .filter-bar {
            display: flex;
            justify-content: center;
            gap: 15px;
            margin-bottom: 40px;
            flex-wrap: wrap;
            padding: 0 20px;
        }
        
        .filter-btn {
            background: transparent;
            border: 2px solid var(--secondary);
            color: var(--text-sub);
            padding: 8px 20px;
            border-radius: 20px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }
        
        .filter-btn:hover, .filter-btn.active {
            background: var(--primary);
            border-color: var(--primary);
            color: white;
            box-shadow: 0 0 15px rgba(233, 69, 96, 0.4);
        }

        /* Grid */
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 20px;
        }
        
        .game-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 30px;
        }

        /* Game Card */
        .game-card {
            background: var(--card-bg);
            border-radius: 15px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.05);
            transition: transform 0.3s, box-shadow 0.3s;
            display: flex;
            flex-direction: column;
            position: relative;
        }
        
        .game-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            border-color: var(--secondary);
        }

        .card-thumb {
            width: 100%;
            height: 180px;
            object-fit: cover;
            background: #000;
            border-bottom: 2px solid var(--secondary);
        }

        .card-content {
            padding: 20px;
            flex-grow: 1;
            display: flex;
            flex-direction: column;
        }

        .card-title {
            font-size: 1.5rem;
            margin-bottom: 10px;
            color: var(--primary);
            font-weight: bold;
        }
        
        .card-desc {
            font-size: 0.95rem;
            color: var(--text-sub);
            margin-bottom: 20px;
            line-height: 1.4;
            flex-grow: 1;
        }

        .card-tags {
            display: flex;
            gap: 8px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        
        .tag {
            background: rgba(15, 52, 96, 0.5);
            color: #8ca0c9;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.8rem;
        }

        .play-btn {
            display: block;
            text-align: center;
            background: linear-gradient(90deg, var(--secondary) 0%, var(--primary) 100%);
            color: white;
            text-decoration: none;
            padding: 12px;
            border-radius: 8px;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: opacity 0.2s;
        }
        
        .play-btn:hover {
            opacity: 0.9;
        }

        /* Footer */
        footer {
            margin-top: 60px;
            text-align: center;
            color: #555;
            font-size: 0.9rem;
        }
    </style>
</head>
<body>

    <header>
        <div style="position:absolute; top:20px; right:20px; z-index:100;">
            <div class="ko-user-info">
                <div class="ko-avatar">👤</div>
                <div class="ko-username" id="ko-username" onclick="KOCore.showUserModal()">游客</div>
            </div>
        </div>
        <h1>KO Game Center</h1>
        <p class="subtitle">创意无极限 · 玩出新花样</p>
    </header>

    <div class="container">
        <!-- Filter Buttons -->
        <div class="filter-bar">
            <button class="filter-btn active" onclick="filterGames('all', this)">全部游戏</button>
            <!-- Dynamic Categories -->
            {categories_html}
        </div>

        <!-- Game Grid -->
        <div class="game-grid">
            {games_html}
        </div>
    </div>

    <footer>
        <p>&copy; {year} KO Games. All Rights Reserved.</p>
    </footer>

    <script>
        // Initialize User Info on Load
        window.onload = function() {
            if(typeof KOCore !== 'undefined') KOCore.loadUser();
        };

        function filterGames(category, btn) {
            // Update buttons
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Filter grid
            const cards = document.querySelectorAll('.game-card');
            cards.forEach(card => {
                const tags = card.dataset.tags || "";
                if (category === 'all' || tags.includes(category)) {
                    card.style.display = 'flex';
                } else {
                    card.style.display = 'none';
                }
            });
        }
    </script>
</body>
</html>
"""

def scan_games():
    games = []
    all_tags = set()

    # Scan directories
    for item in os.listdir(ROOT_DIR):
        dir_path = os.path.join(ROOT_DIR, item)
        if os.path.isdir(dir_path) and not item.startswith('.'):
            info_path = os.path.join(dir_path, 'info.json')
            if os.path.exists(info_path):
                try:
                    with open(info_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                        # Add folder name as context if needed, but entry usually suffices
                        data['folder'] = item
                        
                        # Check thumbnail
                        thumb_svg = os.path.join(item, 'thumbnail.svg')
                        thumb_png = os.path.join(item, 'thumbnail.png')
                        if os.path.exists(thumb_svg):
                            data['thumbnail'] = thumb_svg
                        elif os.path.exists(thumb_png):
                             data['thumbnail'] = thumb_png
                        else:
                             data['thumbnail'] = '' # Fallback?

                        games.append(data)
                        
                        # Collect tags
                        if 'tags' in data:
                            for t in data['tags']:
                                all_tags.add(t)
                                
                except Exception as e:
                    print(f"Error reading {info_path}: {e}")
    
    return games, sorted(list(all_tags))

def generate_html(games, tags):
    games_html = ""
    for game in games:
        tag_str = ",".join(game.get('tags', []))
        
        # Tags HTML
        tags_span = "".join([f'<span class="tag">{t}</span>' for t in game.get('tags', [])])
        
        # Link construction
        link = f"{game['folder']}/{game['entry']}"
        
        card = f"""
        <div class="game-card" data-tags="{tag_str}">
            <img src="{game.get('thumbnail', '')}" alt="{game['title']}" class="card-thumb">
            <div class="card-content">
                <div class="card-title">{game['title']}</div>
                <div class="card-desc">{game['description']}</div>
                <div class="card-tags">
                    {tags_span}
                </div>
                <a href="{link}" class="play-btn">立即开始</a>
            </div>
        </div>
        """
        games_html += card

    categories_html = ""
    for tag in tags:
        categories_html += f'<button class="filter-btn" onclick="filterGames(\'{tag}\', this)">{tag}</button>\n'

    return HTML_TEMPLATE.replace(
        "{year}", str(datetime.datetime.now().year)
    ).replace(
        "{games_html}", games_html
    ).replace(
        "{categories_html}", categories_html
    )

def main():
    print("Scanning games...")
    games, tags = scan_games()
    print(f"Found {len(games)} games and {len(tags)} tags.")
    
    html = generate_html(games, tags)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"Successfully generated {OUTPUT_FILE}")

if __name__ == "__main__":
    main()

