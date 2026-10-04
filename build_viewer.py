import json
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(OUT_DIR, "terrain_data.json")

with open(data_path, "r", encoding="utf-8") as f:
    terrain_data = json.load(f)

terrain_json_str = json.dumps(terrain_data, separators=(',', ':'), ensure_ascii=False)

feature_count = len(terrain_data["features"])
settlement_count = sum(1 for f in terrain_data["features"] if f["category"] == "settlement")
w_km, h_km = terrain_data["size_km"]
size_text = f"{w_km * 0.621371:.0f} × {h_km * 0.621371:.0f} mile"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>Appalachian 3D Topographical Explorer: Berry &amp; Mahantango Mountains, Lykens Valley</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        :root {{
            --sat: env(safe-area-inset-top, 0px);
            --sar: env(safe-area-inset-right, 0px);
            --sab: env(safe-area-inset-bottom, 0px);
            --sal: env(safe-area-inset-left, 0px);
        }}
        html, body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #080c16;
            color: #f1f5f9;
            overflow: hidden;
            width: 100vw;
            height: 100vh;
            height: 100dvh;
            user-select: none;
            -webkit-user-select: none;
            touch-action: none;
        }}
        #canvas-container {{
            width: 100%;
            height: 100%;
            position: absolute;
            top: 0;
            left: 0;
            cursor: grab;
            touch-action: none;
            -webkit-touch-callout: none;
            -webkit-user-select: none;
            user-select: none;
        }}
        #canvas-container:active {{ cursor: grabbing; }}
        #canvas-container canvas {{
            display: block;
            touch-action: none;
        }}
        
        header {{
            position: absolute;
            top: max(16px, var(--sat));
            left: max(16px, var(--sal));
            right: max(16px, var(--sar));
            pointer-events: none;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            z-index: 10;
        }}
        .title-badge {{
            background: rgba(15, 23, 42, 0.94);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            padding: 14px 20px;
            border-radius: 12px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.65);
            pointer-events: auto;
            max-width: 580px;
        }}
        h1 {{
            font-size: 1.15rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .subtitle {{
            font-size: 0.8rem;
            color: #94a3b8;
            line-height: 1.4;
        }}
        .badge-pill {{
            display: inline-block;
            background: #0284c7;
            color: #fff;
            font-size: 0.65rem;
            font-weight: 700;
            text-transform: uppercase;
            padding: 2px 7px;
            border-radius: 6px;
            letter-spacing: 0.5px;
        }}
        .badge-pa {{
            background: #b45309;
        }}
        .badge-towns {{
            background: #d97706;
        }}

        .controls-panel {{
            position: absolute;
            bottom: max(20px, var(--sab));
            left: max(20px, var(--sal));
            background: rgba(15, 23, 42, 0.94);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-radius: 12px;
            padding: 16px;
            width: 320px;
            box-shadow: 0 12px 32px rgba(0,0,0,0.7);
            z-index: 10;
            max-height: calc(100vh - 170px);
            overflow-y: auto;
            touch-action: pan-y;
            -webkit-overflow-scrolling: touch;
            overscroll-behavior: contain;
        }}
        .controls-panel::-webkit-scrollbar {{
            width: 6px;
        }}
        .controls-panel::-webkit-scrollbar-track {{
            background: rgba(15, 23, 42, 0.6);
            border-radius: 3px;
        }}
        .controls-panel::-webkit-scrollbar-thumb {{
            background: #334155;
            border-radius: 3px;
        }}
        .controls-panel::-webkit-scrollbar-thumb:hover {{
            background: #475569;
        }}
        .control-group {{ margin-bottom: 12px; }}
        .control-group:last-child {{ margin-bottom: 0; }}
        .control-group label {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.76rem;
            font-weight: 600;
            color: #cbd5e1;
            margin-bottom: 5px;
        }}
        .val-badge {{
            color: #38bdf8;
            font-family: monospace;
            font-weight: 700;
        }}
        .control-group input[type="range"] {{
            -webkit-appearance: none;
            appearance: none;
            width: 100%;
            height: 7px;
            border-radius: 4px;
            background: #334155;
            outline: none;
            cursor: pointer;
            margin: 6px 0;
            touch-action: none;
            user-select: none;
            -webkit-user-select: none;
        }}
        .control-group input[type="range"]::-webkit-slider-thumb {{
            -webkit-appearance: none;
            appearance: none;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: #38bdf8;
            border: 2px solid #ffffff;
            box-shadow: 0 2px 6px rgba(0,0,0,0.6);
            cursor: pointer;
            transition: transform 0.1s, background-color 0.1s;
        }}
        .control-group input[type="range"]::-moz-range-thumb {{
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: #38bdf8;
            border: 2px solid #ffffff;
            box-shadow: 0 2px 6px rgba(0,0,0,0.6);
            cursor: pointer;
        }}
        .control-group input[type="range"]:active::-webkit-slider-thumb {{
            transform: scale(1.15);
            background: #0284c7;
        }}
        .btn-group {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 6px;
            margin-top: 5px;
        }}
        .btn-group-3 {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 5px;
            margin-top: 5px;
        }}
        button.action-btn {{
            background: #1e293b;
            color: #e2e8f0;
            border: 1px solid #475569;
            border-radius: 6px;
            padding: 7px 8px;
            font-size: 0.72rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.15s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            touch-action: manipulation;
        }}
        button.action-btn:hover {{
            background: #38bdf8;
            color: #0f172a;
            border-color: #38bdf8;
        }}
        button.action-btn.active {{
            background: #0284c7;
            color: #fff;
            border-color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
        }}

        .corridors-card {{
            position: absolute;
            top: max(20px, var(--sat));
            right: max(20px, var(--sar));
            background: rgba(15, 23, 42, 0.94);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-radius: 12px;
            padding: 12px 16px;
            width: 280px;
            box-shadow: 0 12px 32px rgba(0,0,0,0.7);
            z-index: 10;
            touch-action: pan-y;
            -webkit-overflow-scrolling: touch;
        }}
        .corridor-title {{
            font-size: 0.76rem;
            font-weight: 700;
            color: #cbd5e1;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .corridor-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(30, 41, 59, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 6px;
            padding: 5px 8px;
            margin-bottom: 5px;
            font-size: 0.70rem;
            cursor: pointer;
            transition: background 0.15s, border-color 0.15s;
            touch-action: manipulation;
        }}
        .corridor-item:hover {{
            background: rgba(56, 189, 248, 0.18);
            border-color: #38bdf8;
        }}
        .corridor-item strong {{ color: #f8fafc; }}
        .corridor-item span {{ color: #94a3b8; font-size: 0.65rem; }}

        .legend-card {{
            position: absolute;
            bottom: max(20px, var(--sab));
            right: max(20px, var(--sar));
            background: rgba(15, 23, 42, 0.94);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-radius: 12px;
            padding: 12px 16px;
            width: 280px;
            box-shadow: 0 12px 32px rgba(0,0,0,0.7);
            z-index: 10;
        }}
        .legend-title {{
            font-size: 0.75rem;
            font-weight: 700;
            color: #cbd5e1;
            margin-bottom: 7px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .legend-bar {{
            height: 12px;
            border-radius: 4px;
            background: linear-gradient(to right, #0284c7 0%, #15803d 15%, #65a30d 35%, #eab308 55%, #b45309 78%, #f8fafc 100%);
            border: 1px solid rgba(255,255,255,0.2);
            margin-bottom: 5px;
        }}
        .legend-ticks {{
            display: flex;
            justify-content: space-between;
            font-size: 0.65rem;
            color: #94a3b8;
            font-family: monospace;
        }}

        #feature-modal {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: rgba(15, 23, 42, 0.96);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid #38bdf8;
            border-radius: 14px;
            padding: 18px 22px;
            width: 380px;
            max-width: 90vw;
            box-shadow: 0 20px 45px rgba(0,0,0,0.85);
            z-index: 120;
            display: none;
        }}
        #feature-modal h3 {{
            font-size: 1.05rem;
            font-weight: 700;
            color: #f8fafc;
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        #feature-modal .feat-elev {{
            font-size: 0.82rem;
            color: #38bdf8;
            font-weight: 700;
            font-family: monospace;
            margin-bottom: 8px;
        }}
        #feature-modal .feat-desc {{
            font-size: 0.78rem;
            color: #cbd5e1;
            line-height: 1.45;
            margin-bottom: 12px;
        }}
        #feature-modal .modal-btns {{
            display: flex;
            justify-content: flex-end;
            gap: 8px;
        }}

        #probe-card {{
            position: absolute;
            top: max(20px, var(--sat));
            left: 50%;
            transform: translateX(-50%);
            background: rgba(15, 23, 42, 0.95);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(56, 189, 248, 0.6);
            border-radius: 10px;
            padding: 8px 16px;
            min-width: 240px;
            display: none;
            z-index: 15;
            box-shadow: 0 10px 25px rgba(0,0,0,0.7);
            text-align: center;
            pointer-events: none;
            transition: opacity 0.25s ease;
        }}
        #probe-card h3 {{
            font-size: 0.65rem;
            font-weight: 700;
            color: #38bdf8;
            margin-bottom: 1px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        #probe-val {{
            font-size: 1.05rem;
            font-weight: 700;
            color: #f8fafc;
            font-family: monospace;
        }}
        #probe-sub {{
            font-size: 0.68rem;
            color: #94a3b8;
            margin-top: 1px;
            font-family: monospace;
        }}

        #poi-container {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            pointer-events: none;
            z-index: 5;
        }}

        .poi-label {{
            position: absolute;
            transform: translate(-50%, -100%);
            padding: 4px 8px;
            background: rgba(15, 23, 42, 0.94);
            border: 1px solid #38bdf8;
            color: #fff;
            font-size: 0.72rem;
            font-weight: 600;
            border-radius: 6px;
            pointer-events: auto;
            white-space: nowrap;
            box-shadow: 0 4px 14px rgba(0,0,0,0.65);
            transition: opacity 0.15s, transform 0.15s;
            cursor: pointer;
            touch-action: manipulation;
        }}
        .poi-label:hover {{
            transform: translate(-50%, -105%) scale(1.06);
            z-index: 100 !important;
        }}
        .poi-label.borough {{
            border-color: #f59e0b;
            color: #fef3c7;
        }}
        .poi-label.village {{
            border-color: #38bdf8;
            color: #e0f2fe;
        }}
        .poi-label.mountain {{
            border-color: #f97316;
            color: #fed7aa;
        }}
        .poi-label.mountain-north {{
            border-color: #ef4444;
            color: #fca5a5;
        }}
        .poi-label.valley {{
            border-color: #06b6d4;
            color: #a5f3fc;
        }}
        .poi-label.river {{
            border-color: #0284c7;
            color: #bae6fd;
        }}
        .poi-label::after {{
            content: "";
            position: absolute;
            bottom: -5px;
            left: 50%;
            transform: translateX(-50%);
            border-width: 5px 5px 0;
            border-style: solid;
            border-color: rgba(15, 23, 42, 0.94) transparent transparent;
        }}
        .tag-pill {{
            font-size: 0.58rem;
            font-weight: 700;
            padding: 1px 4px;
            border-radius: 3px;
            margin-left: 4px;
            text-transform: uppercase;
        }}
        .tag-pill.bor {{ background: #b45309; color: #fff; }}
        .tag-pill.vil {{ background: #0369a1; color: #fff; }}
        .tag-pill.geo {{ background: #b91c1c; color: #fff; }}
        .tag-pill.wat {{ background: #0e7490; color: #fff; }}
        .tag-pill.cul {{ background: #4d7c0f; color: #fff; }}
        .tag-pill.ham {{ background: #334155; color: #e2e8f0; }}

        .poi-label.hamlet {{
            border-color: #64748b;
            color: #cbd5e1;
            padding: 2px 6px;
            font-size: 0.64rem;
            font-weight: 500;
            background: rgba(15, 23, 42, 0.82);
        }}
        .poi-label.peak {{ border-color: #fb923c; color: #ffedd5; }}
        .poi-label.stream {{
            border-color: #22d3ee;
            color: #cffafe;
            font-style: italic;
            background: rgba(8, 47, 73, 0.88);
        }}
        .poi-label.park, .poi-label.landmark {{ border-color: #84cc16; color: #ecfccb; }}
        .poi-label.gateway {{ border-color: #a78bfa; color: #ede9fe; }}

        .layer-key {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 3px 10px;
            margin-top: 8px;
            padding-top: 7px;
            border-top: 1px solid rgba(255,255,255,0.1);
            font-size: 0.64rem;
            color: #94a3b8;
        }}
        .layer-key span {{ display: flex; align-items: center; gap: 6px; }}
        .layer-key i {{ display: inline-block; width: 18px; height: 0; border-top: 3px solid; flex: none; }}
        .layer-key i.dash {{ border-top-style: dashed; }}
        .legend-source {{ margin-top: 6px; font-size: 0.56rem; color: #64748b; line-height: 1.3; }}

        #place-search {{
            width: 100%;
            margin: 2px 0 8px;
            padding: 7px 9px;
            border-radius: 6px;
            border: 1px solid #475569;
            background: #0f172a;
            color: #f1f5f9;
            font-size: 0.74rem;
            outline: none;
        }}
        #place-search:focus {{ border-color: #38bdf8; }}
        #modal-place {{ font-size: 0.72rem; color: #a5b4fc; margin: -4px 0 8px; }}
        #probe-near {{ font-size: 0.66rem; color: #fbbf24; margin-top: 2px; font-family: monospace; }}

        .nav-hint {{
            margin-top: 8px;
            font-size: 0.68rem;
            color: #64748b;
            line-height: 1.4;
        }}
        #geo-badge {{
            margin-top: 8px;
            padding-top: 8px;
            border-top: 1px solid rgba(255,255,255,0.1);
            font-size: 0.68rem;
            color: #94a3b8;
        }}

        /* Auto-Hide and Smooth Transitions for Overlay Panels */
        .title-badge,
        .controls-panel,
        .corridors-card,
        .legend-card {{
            transition: opacity 0.35s cubic-bezier(0.16, 1, 0.3, 1),
                        transform 0.35s cubic-bezier(0.16, 1, 0.3, 1),
                        visibility 0.35s;
            will-change: transform, opacity;
        }}

        body.hud-hidden header .title-badge {{
            opacity: 0;
            transform: translateY(-30px);
            pointer-events: none;
            visibility: hidden;
        }}
        body.hud-hidden .controls-panel {{
            opacity: 0;
            transform: translateX(-360px);
            pointer-events: none;
            visibility: hidden;
        }}
        body.hud-hidden .corridors-card {{
            opacity: 0;
            transform: translateX(340px);
            pointer-events: none;
            visibility: hidden;
        }}
        body.hud-hidden .legend-card {{
            opacity: 0;
            transform: translateX(340px);
            pointer-events: none;
            visibility: hidden;
        }}

        /* Floating Controls Toggle Button */
        #floating-hud-toggle {{
            position: absolute;
            bottom: max(20px, var(--sab));
            left: max(20px, var(--sal));
            z-index: 100;
            display: flex;
            align-items: center;
            gap: 9px;
            background: rgba(15, 23, 42, 0.92);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.45);
            color: #f8fafc;
            padding: 10px 18px;
            min-height: 44px;
            border-radius: 24px;
            cursor: pointer;
            box-shadow: 0 10px 25px rgba(0,0,0,0.65), 0 0 16px rgba(56, 189, 248, 0.25);
            font-size: 0.8rem;
            font-weight: 600;
            opacity: 0;
            transform: translateY(12px) scale(0.92);
            pointer-events: none;
            visibility: hidden;
            touch-action: manipulation;
            transition: opacity 0.3s cubic-bezier(0.16, 1, 0.3, 1),
                        transform 0.3s cubic-bezier(0.16, 1, 0.3, 1),
                        background 0.15s, border-color 0.15s, box-shadow 0.15s, visibility 0.3s;
        }}
        #floating-hud-toggle:hover {{
            background: rgba(30, 41, 59, 0.98);
            border-color: #38bdf8;
            box-shadow: 0 12px 30px rgba(0,0,0,0.75), 0 0 24px rgba(56, 189, 248, 0.45);
            transform: translateY(-2px) scale(1.02);
        }}
        body.hud-hidden #floating-hud-toggle {{
            opacity: 1;
            transform: translateY(0) scale(1);
            pointer-events: auto;
            visibility: visible;
        }}
        #floating-hud-toggle svg {{
            color: #38bdf8;
            transition: transform 0.4s ease;
        }}
        #floating-hud-toggle:hover svg {{
            transform: rotate(45deg);
        }}
        .hud-badge-key {{
            background: rgba(56, 189, 248, 0.2);
            color: #38bdf8;
            font-size: 0.65rem;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 4px;
            border: 1px solid rgba(56, 189, 248, 0.4);
            font-family: monospace;
        }}

        /* Panel Top-Bar & Pin Controls */
        .panel-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 10px;
            margin-bottom: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }}
        .panel-title-area {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.82rem;
            font-weight: 700;
            color: #f1f5f9;
            letter-spacing: 0.3px;
        }}
        .panel-header-buttons {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .header-btn {{
            background: #1e293b;
            border: 1px solid rgba(255, 255, 255, 0.15);
            color: #94a3b8;
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 0.68rem;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 5px;
            transition: all 0.15s ease;
            touch-action: manipulation;
        }}
        .header-btn:hover {{
            background: #334155;
            color: #f8fafc;
            border-color: #38bdf8;
        }}
        .header-btn.pinned {{
            background: rgba(2, 132, 199, 0.25);
            border-color: #38bdf8;
            color: #38bdf8;
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.3);
        }}
        .header-btn.close-btn {{
            padding: 4px 6px;
        }}
        .header-btn.close-btn:hover {{
            background: rgba(239, 68, 68, 0.2);
            border-color: #ef4444;
            color: #fca5a5;
        }}

        /* Card Collapse & Header Chevron Buttons */
        .card-collapse-btn {{
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.12);
            color: #94a3b8;
            font-size: 0.68rem;
            cursor: pointer;
            padding: 2px 6px;
            border-radius: 4px;
            line-height: 1;
            transition: all 0.15s ease;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            touch-action: manipulation;
        }}
        .card-collapse-btn:hover {{
            background: rgba(56, 189, 248, 0.18);
            border-color: #38bdf8;
            color: #38bdf8;
        }}
        .card-collapsed .card-content {{
            display: none !important;
        }}
        .card-collapsed .card-collapse-btn span {{
            transform: rotate(-90deg);
        }}
        .controls-panel.card-collapsed {{
            max-height: 52px;
            overflow: hidden;
            padding-bottom: 8px;
        }}
        .controls-panel.card-collapsed .panel-header {{
            margin-bottom: 0;
            border-bottom: none;
            padding-bottom: 0;
        }}
        .corridors-card.card-collapsed {{
            padding-bottom: 8px;
        }}
        .corridors-card.card-collapsed .corridor-title {{
            margin-bottom: 0;
        }}
        .legend-card.card-collapsed {{
            padding-bottom: 8px;
        }}
        .legend-card.card-collapsed .legend-title {{
            margin-bottom: 0;
        }}
        .card-collapse-btn span {{
            display: inline-block;
            transition: transform 0.2s ease;
        }}

        /* ==========================================================================
           Responsive Mobile Adaptations (<= 768px width or <= 500px height)
           ========================================================================== */
        @media (max-width: 768px), (max-height: 500px) {{
            header {{
                top: max(8px, var(--sat));
                left: max(8px, var(--sal));
                right: max(8px, var(--sar));
                display: flex;
                justify-content: flex-start;
                align-items: flex-start;
                pointer-events: none;
                z-index: 25;
            }}
            .title-badge {{
                pointer-events: auto;
                width: auto;
                max-width: calc(100vw - 130px);
                padding: 6px 10px;
                border-radius: 12px;
                transition: max-width 0.3s ease, padding 0.3s ease, transform 0.35s ease, opacity 0.35s ease;
            }}
            .title-badge.card-collapsed {{
                padding: 5px 9px;
                max-height: 40px;
                overflow: hidden;
            }}
            .title-badge:not(.card-collapsed) {{
                max-width: min(340px, calc(100vw - 16px));
                max-height: calc(100vh - 80px);
                overflow-y: auto;
                touch-action: pan-y;
                z-index: 75;
            }}
            h1 {{
                font-size: 0.80rem;
                gap: 5px;
                line-height: 1.25;
                margin-bottom: 0;
                white-space: nowrap;
            }}
            .title-badge:not(.card-collapsed) h1 {{
                white-space: normal;
                margin-bottom: 4px;
            }}
            .subtitle {{
                font-size: 0.70rem;
                line-height: 1.35;
                margin-top: 4px;
            }}
            .badge-pill {{
                font-size: 0.54rem;
                padding: 1px 4px;
            }}
            .badge-towns,
            .badge-pa {{
                display: none; /* Keep collapsed title strictly 1-line on mobile viewports */
            }}

            /* Corridors Card: Docked at top right */
            .corridors-card {{
                top: max(8px, var(--sat));
                right: max(8px, var(--sar));
                width: auto;
                max-width: min(280px, calc(100vw - 16px));
                padding: 8px 12px;
                border-radius: 12px;
                z-index: 24;
                transition: top 0.25s ease, transform 0.35s ease, opacity 0.35s ease, max-height 0.25s ease;
            }}
            .corridors-card.card-collapsed {{
                top: max(8px, var(--sat));
                padding: 5px 9px;
                width: auto;
                max-width: none;
                max-height: 40px;
                overflow: hidden;
            }}
            .corridors-card:not(.card-collapsed) {{
                top: calc(max(8px, var(--sat)) + 46px);
                max-height: calc(100vh - 120px);
                overflow-y: auto;
                touch-action: pan-y;
                -webkit-overflow-scrolling: touch;
                z-index: 70;
            }}
            .corridors-card.card-collapsed .corridor-title {{
                margin-bottom: 0;
                font-size: 0.72rem;
                gap: 5px;
            }}
            .corridors-card.card-collapsed .corridor-title-extra,
            .corridors-card.card-collapsed .corridor-orient-hint {{
                display: none !important;
            }}
            .corridor-item {{
                min-height: 44px;
                padding: 6px 10px;
                font-size: 0.72rem;
            }}

            /* Legend Card: Positioned at bottom right */
            .legend-card {{
                bottom: max(8px, var(--sab));
                right: max(8px, var(--sar));
                width: auto;
                max-width: min(280px, calc(100vw - 16px));
                padding: 8px 12px;
                border-radius: 12px;
                z-index: 22;
                transition: bottom 0.25s ease, transform 0.35s ease, opacity 0.35s ease, visibility 0.35s ease;
            }}
            .legend-card.card-collapsed {{
                bottom: max(8px, var(--sab));
                right: max(8px, var(--sar));
                padding: 5px 9px;
                width: auto;
                max-width: none;
                max-height: 40px;
                overflow: hidden;
            }}
            .legend-card:not(.card-collapsed) {{
                bottom: calc(max(8px, var(--sab)) + 46px);
                right: max(8px, var(--sar));
                z-index: 55;
            }}
            .legend-card.card-collapsed .legend-title {{
                margin-bottom: 0;
                font-size: 0.72rem;
                gap: 5px;
            }}
            .legend-card.card-collapsed .legend-unit-extra,
            .legend-card.card-collapsed .legend-scale-hint {{
                display: none !important;
            }}
            .legend-title {{
                font-size: 0.70rem;
                margin-bottom: 5px;
            }}
            .legend-bar {{
                height: 10px;
                margin-bottom: 4px;
            }}
            .legend-ticks {{
                font-size: 0.60rem;
            }}

            /* Controls Panel: Sleek mobile bottom drawer / sheet */
            .controls-panel {{
                left: max(8px, var(--sal));
                right: max(8px, var(--sar));
                bottom: max(8px, var(--sab));
                width: auto;
                max-width: 440px;
                margin: 0 auto;
                max-height: min(72vh, 520px);
                padding: 12px 14px;
                border-radius: 16px;
                z-index: 60;
                touch-action: pan-y;
                -webkit-overflow-scrolling: touch;
                overscroll-behavior: contain;
            }}
            .controls-panel.card-collapsed {{
                max-height: 40px;
                width: auto;
                max-width: none;
                padding: 5px 9px;
                bottom: max(8px, var(--sab));
                left: max(8px, var(--sal));
                right: auto;
                margin: 0;
                border-radius: 12px;
                overflow: hidden;
            }}
            .controls-panel.card-collapsed #pin-btn,
            .controls-panel.card-collapsed #hud-hide-btn,
            .controls-panel.card-collapsed .panel-title-extra {{
                display: none !important;
            }}
            .controls-panel.card-collapsed .panel-title-area span {{
                font-size: 0.74rem;
            }}

            /* Hide bottom-right legend pill when controls bottom-sheet drawer is open */
            body:has(.controls-panel:not(.card-collapsed)) .legend-card,
            body.controls-expanded .legend-card {{
                display: none !important;
                opacity: 0 !important;
                pointer-events: none !important;
                visibility: hidden !important;
                transform: translateY(20px);
            }}

            /* Hide top-right corridors pill when title description dropdown is open */
            body:has(#title-card:not(.card-collapsed)) .corridors-card,
            body.title-expanded .corridors-card {{
                display: none !important;
                opacity: 0 !important;
                pointer-events: none !important;
                visibility: hidden !important;
                transform: translateY(-20px);
            }}

            /* Smooth Mobile Drawer Dismiss Animation (Vertical only to prevent horizontal overflow) */
            body.hud-hidden .controls-panel {{
                transform: translateY(120%);
                opacity: 0;
                visibility: hidden;
                pointer-events: none;
            }}
            body.hud-hidden .corridors-card {{
                transform: translateY(-40px);
                opacity: 0;
                visibility: hidden;
                pointer-events: none;
            }}
            body.hud-hidden .legend-card {{
                transform: translateY(40px);
                opacity: 0;
                visibility: hidden;
                pointer-events: none;
            }}
            body.hud-hidden header .title-badge {{
                transform: translateY(-40px);
                opacity: 0;
                visibility: hidden;
                pointer-events: none;
            }}

            /* Touch-Friendly Action Targets (min 44px) */
            button.action-btn {{
                min-height: 44px;
                padding: 8px 10px;
                font-size: 0.78rem;
                touch-action: manipulation;
            }}
            .btn-group {{
                grid-template-columns: 1fr 1fr;
                gap: 8px;
            }}
            .btn-group-3 {{
                grid-template-columns: 1fr 1fr 1fr;
                gap: 6px;
            }}
            .card-collapse-btn {{
                min-width: 44px;
                min-height: 44px;
                font-size: 0.85rem;
                touch-action: manipulation;
            }}
            .header-btn {{
                min-height: 44px;
                min-width: 44px;
                padding: 6px 10px;
                touch-action: manipulation;
            }}
            .header-btn.close-btn {{
                min-width: 44px;
                min-height: 44px;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                touch-action: manipulation;
            }}

            /* Floating Controls Toggle */
            #floating-hud-toggle {{
                min-height: 44px;
                padding: 10px 18px;
                bottom: max(12px, var(--sab));
                left: max(12px, var(--sal));
                font-size: 0.82rem;
                touch-action: manipulation;
            }}
            .hud-badge-key {{
                display: none;
            }}

            /* Probe Card on Mobile */
            #probe-card {{
                top: calc(max(8px, var(--sat)) + 48px);
                max-width: calc(100vw - 24px);
                padding: 6px 12px;
                min-width: 200px;
                z-index: 30;
            }}
            #probe-val {{
                font-size: 0.90rem;
            }}
            #probe-sub {{
                font-size: 0.62rem;
            }}

            /* Mobile POI Labels */
            .poi-label {{
                font-size: 0.62rem;
                padding: 3px 6px;
                border-radius: 5px;
                touch-action: manipulation;
            }}
            .poi-label strong {{
                font-size: 0.65rem;
            }}
            .poi-label span {{
                font-size: 0.58rem !important;
            }}
            .tag-pill {{
                font-size: 0.50rem;
                padding: 1px 3px;
                margin-left: 2px;
            }}

            /* Modal on Mobile */
            #feature-modal {{
                width: calc(100vw - 28px);
                max-width: 360px;
                padding: 14px 16px;
                border-radius: 14px;
            }}
            #feature-modal h3 {{
                font-size: 0.95rem;
            }}
            #feature-modal .feat-elev {{
                font-size: 0.76rem;
            }}
            #feature-modal .feat-desc {{
                font-size: 0.72rem;
                line-height: 1.4;
            }}
            #feature-modal .modal-btns button.action-btn {{
                min-height: 44px;
                padding: 8px 16px;
                font-size: 0.80rem;
            }}
        }}

        @media (max-height: 500px) and (orientation: landscape) {{
            .controls-panel {{
                max-height: calc(100vh - 16px);
                max-width: 300px;
                left: max(8px, var(--sal));
                right: auto;
                bottom: max(8px, var(--sab));
                margin: 0;
            }}
            .corridors-card:not(.card-collapsed) {{
                max-height: calc(100vh - 56px);
                max-width: 250px;
                overflow-y: auto;
            }}
        }}

        @media (max-width: 480px) {{
            .title-badge {{
                max-width: calc(100vw - 110px);
            }}
            .title-text-extra {{
                display: none;
            }}
            h1 {{
                font-size: 0.78rem;
            }}
            .panel-title-area {{
                font-size: 0.74rem;
            }}
            .btn-group-3 {{
                gap: 4px;
            }}
            .btn-group-3 button.action-btn {{
                font-size: 0.70rem;
                padding: 8px 3px;
            }}
        }}

        @media (max-width: 360px) {{
            .title-badge {{
                max-width: calc(100vw - 100px);
            }}
            .title-badge .badge-pill {{
                display: none;
            }}
            h1 {{
                font-size: 0.72rem;
            }}
            .corridors-card.card-collapsed {{
                padding: 4px 6px;
            }}
            .legend-card.card-collapsed {{
                padding: 4px 6px;
            }}
            .controls-panel.card-collapsed {{
                padding: 4px 6px;
            }}
        }}
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
    <div id="canvas-container"></div>
    <header>
        <div class="title-badge" id="title-card">
            <h1>
                <span class="title-text">Appalachian 3D<span class="title-text-extra"> Topography</span></span>
                <span class="badge-pill">USGS DEM</span>
                <span class="badge-pill badge-pa">PA</span>
                <span class="badge-pill badge-towns">{settlement_count} Places</span>
                <button id="toggle-title-btn" class="card-collapse-btn" style="margin-left: auto;" title="Collapse / Expand Description"><span>▾</span></button>
            </h1>
            <div class="card-content">
                <p class="subtitle" style="margin-top: 4px;">
                    {size_text} 3D model of the Ridge-and-Valley from <strong>Peters Mountain</strong> and the <strong>Juniata confluence</strong> to <strong>Line Mountain</strong>, centred on <strong>Berry Mountain</strong>, <strong>Lykens Valley</strong> and <strong>Mahantango Mountain</strong>. Includes roads, streams, rail, township lines, 100-ft contours and {feature_count} labelled places.
                </p>
            </div>
        </div>
    </header>

    <div id="probe-card">
        <h3>Terrain Cursor Probe</h3>
        <div id="probe-val">-- ft</div>
        <div id="probe-sub">Lat: -- | Lon: --</div>
        <div id="probe-near"></div>
    </div>

    <!-- Regional Border Corridors -->
    <div class="corridors-card" id="corridors-card">
        <div class="corridor-title">
            <span>Find &amp; <span class="corridor-title-extra">Regional </span>Gateways</span>
            <div style="display: flex; align-items: center; gap: 6px;">
                <span class="corridor-orient-hint" style="font-size: 0.65rem; color: #38bdf8;">Click to Fly</span>
                <button id="toggle-corridors-btn" class="card-collapse-btn" title="Collapse / Expand Gateways"><span>▾</span></button>
            </div>
        </div>
        <div class="card-content">
            <input id="place-search" list="place-list" placeholder="Search {feature_count} towns, ridges, creeks…" autocomplete="off">
            <datalist id="place-list"></datalist>
            <div id="corridor-list"></div>
        </div>
    </div>

    <!-- Controls Panel -->
    <div class="controls-panel" id="controls-panel">
        <div class="panel-header">
            <div class="panel-title-area">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="3"></circle>
                    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
                </svg>
                <span>Controls<span class="panel-title-extra"> &amp; Layers</span></span>
            </div>
            <div class="panel-header-buttons">
                <button id="pin-btn" class="header-btn" title="Pin controls (keep always visible)">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
                        <path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6l.8.8.8-.8v-6H18v-2l-2-2z"/>
                    </svg>
                    <span id="pin-text">Auto-Hide</span>
                </button>
                <button id="toggle-controls-btn" class="header-btn card-collapse-btn" title="Collapse / Expand Controls Panel">
                    <span>▾</span>
                </button>
                <button id="hud-hide-btn" class="header-btn close-btn" title="Hide All Overlay Windows (Press H)">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="18" y1="6" x2="6" y2="18"></line>
                        <line x1="6" y1="6" x2="18" y2="18"></line>
                    </svg>
                </button>
            </div>
        </div>

        <div class="card-content" id="controls-panel-body">
            <div class="control-group">
                <label>
                    <span>Vertical Relief Exaggeration</span>
                    <span class="val-badge" id="exag-val">3.0x</span>
                </label>
                <input type="range" id="exag-slider" min="1.0" max="6.0" step="0.1" value="3.0">
            </div>

            <div class="control-group">
                <label>
                    <span>Sun Light Azimuth</span>
                    <span class="val-badge" id="sun-val">315° NW</span>
                </label>
                <input type="range" id="sun-slider" min="0" max="360" step="5" value="315">
            </div>

            <div class="control-group">
                <label>Camera Presets</label>
                <div class="btn-group">
                    <button class="action-btn active" id="btn-valley">Valley Flight</button>
                    <button class="action-btn" id="btn-central">Central Valley</button>
                    <button class="action-btn" id="btn-lykens">Eastern Mining</button>
                    <button class="action-btn" id="btn-gap">River Gap</button>
                    <button class="action-btn" id="btn-mahantango">North Gaps</button>
                    <button class="action-btn" id="btn-south">Halifax &amp; Peters</button>
                    <button class="action-btn" id="btn-confluence">Juniata Mouth</button>
                    <button class="action-btn" id="btn-topdown">Top-Down Map</button>
                </div>
            </div>

            <div class="control-group">
                <label>Map Layers</label>
                <div class="btn-group-3">
                    <button class="action-btn active" id="lyr-roads">Roads</button>
                    <button class="action-btn active" id="lyr-water">Streams</button>
                    <button class="action-btn active" id="lyr-contours">Contours</button>
                    <button class="action-btn active" id="lyr-rail">Rail</button>
                    <button class="action-btn active" id="lyr-bounds">Boundaries</button>
                    <button class="action-btn active" id="lyr-hamlets">Hamlets</button>
                </div>
            </div>

            <div class="control-group">
                <label>Town &amp; Landmark Labels</label>
                <div class="btn-group-3">
                    <button class="action-btn active" id="lbl-all">All</button>
                    <button class="action-btn" id="lbl-major">Boroughs</button>
                    <button class="action-btn" id="lbl-off">Off</button>
                </div>
            </div>

            <div class="control-group">
                <label>Rendering &amp; Animation</label>
                <div class="btn-group">
                    <button class="action-btn" id="tour-btn">Tour Orbit</button>
                    <button class="action-btn" id="wire-btn">Wireframe</button>
                    <button class="action-btn" id="reset-btn">Reset View</button>
                    <button class="action-btn" id="btn-regional">Overview</button>
                </div>
            </div>

            <div id="geo-badge">
                <strong>Geology:</strong> Folded Alleghanian sandstone ramparts enclosing fertile agricultural Devonian red shale basin, breached by antecedent Susquehanna River.
            </div>

            <div class="nav-hint">
                <strong>Navigation:</strong> Left-drag to Rotate | Right-drag to Pan | Scroll to Zoom | Click any pin for history.<br>
                <strong>Overlay:</strong> Controls auto-hide when navigating. Press <strong>H</strong> to toggle, or click <strong>Pin</strong> to keep open.
            </div>
        </div>
    </div>

    <!-- Feature Inspector Modal -->
    <div id="feature-modal">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 4px;">
            <h3 id="modal-name" style="margin-bottom: 0;">Town Name <span id="modal-type-badge" class="tag-pill bor">Borough</span></h3>
            <button id="modal-x-btn" class="header-btn close-btn" style="min-width: 32px; min-height: 32px; margin-left: 8px;" title="Close Modal">✕</button>
        </div>
        <div class="feat-elev" id="modal-elev">Elevation: -- ft AMSL</div>
        <div id="modal-place"></div>
        <div class="feat-desc" id="modal-desc">Description of the town or feature.</div>
        <div class="modal-btns">
            <button class="action-btn" id="modal-fly-btn" style="background:#0284c7; color:#fff;">Fly Here</button>
            <button class="action-btn" id="modal-close-btn">Close</button>
        </div>
    </div>

    <div class="legend-card" id="legend-card">
        <div class="legend-title">
            <span>Elevation<span class="legend-unit-extra"> (AMSL)</span></span>
            <div style="display: flex; align-items: center; gap: 6px;">
                <span class="legend-scale-hint">Hypsometric Scale</span>
                <button id="toggle-legend-btn" class="card-collapse-btn" title="Collapse / Expand Legend"><span>▾</span></button>
            </div>
        </div>
        <div class="card-content">
            <div class="legend-bar"></div>
            <div class="legend-ticks" id="legend-ticks"></div>
            <div class="layer-key">
                <span><i style="border-color:#f97316"></i>US / PA route</span>
                <span><i style="border-color:#fde68a"></i>Local road</span>
                <span><i style="border-color:#38bdf8"></i>Stream / river</span>
                <span><i class="dash" style="border-color:#e2e8f0"></i>Railroad</span>
                <span><i class="dash" style="border-color:#c084fc"></i>County line</span>
                <span><i class="dash" style="border-color:#94a3b8"></i>Township</span>
                <span><i style="border-color:#3f2a14; border-top-width:1px"></i>100-ft contour</span>
                <span><i style="border-color:#1e1205; border-top-width:2px"></i>500-ft index</span>
            </div>
            <div class="legend-source">Elevation: USGS 3DEP via AWS Terrain Tiles · Map data © OpenStreetMap contributors (ODbL)</div>
        </div>
    </div>

    <!-- Floating HUD Controls Toggle Button -->
    <button id="floating-hud-toggle" title="Show Controls (Press H)">
        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="3"></circle>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
        </svg>
        <span>Controls</span>
        <span class="hud-badge-key">H</span>
    </button>

    <div id="poi-container"></div>

    <script>
        const TERRAIN_DATA = {terrain_json_str};

        let scene, camera, renderer, controls;
        let terrainMesh, wireframeMesh, baseSkirtGroup;
        let skirtGeoms = [];
        let pois = [];
        let isTouring = false;
        let tourAngle = 0;
        let currentExaggeration = 3.0;
        let labelFilter = "all"; // "all", "major", "off"
        let raycaster = new THREE.Raycaster();
        let mouse = new THREE.Vector2();
        let sunLight;
        let selectedPOI = null;

        const ROWS = TERRAIN_DATA.shape[0];
        const COLS = TERRAIN_DATA.shape[1];
        const ELEV = TERRAIN_DATA.elevations_ft;
        const LATS = TERRAIN_DATA.lats;
        const LONS = TERRAIN_DATA.lons;
        const MIN_E = TERRAIN_DATA.elev_min_ft;
        const MAX_E = TERRAIN_DATA.elev_max_ft;
        const B = TERRAIN_DATA.bounds;
        const OVL = TERRAIN_DATA.overlays || {{ roads: [], streams: [], water: [], rails: [], boundaries: [] }};

        // Flat copy of the DEM for fast bilinear sampling
        const ELEVF = new Float32Array(ROWS * COLS);
        for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) ELEVF[r * COLS + c] = ELEV[r][c];

        // World is 120 units wide; height and relief follow the true km footprint (1.0x = true scale)
        const SIZE_KM = TERRAIN_DATA.size_km || [35.4, 21.1];
        const WORLD_W = 120.0;
        const WORLD_H = WORLD_W * (SIZE_KM[1] / SIZE_KM[0]);
        const BASE_RELIEF_UNIT = ((MAX_E - MIN_E) * 0.0003048) * (WORLD_W / SIZE_KM[0]);
        const PEDESTAL_BASE_Y = -1.8;
        const IS_MOBILE = window.innerWidth <= 768 || window.innerHeight <= 500;

        const layers = {{ roads: true, water: true, contours: true, rail: true, bounds: true, hamlets: true }};
        let mapCanvas, mapCtx, mapTexture, baseLayer, contourLayer;

        let isCamTransitioning = false;
        let camStartPos = new THREE.Vector3();
        let camEndPos = new THREE.Vector3();
        let targetStartPos = new THREE.Vector3();
        let targetEndPos = new THREE.Vector3();
        let camTransitionProgress = 0;

        function init() {{
            const container = document.getElementById("canvas-container");

            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x080c16);
            scene.fog = new THREE.FogExp2(0x080c16, 0.0026);

            camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.5, 1200);
            camera.position.set(-45, 16, 12);

            renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            container.appendChild(renderer.domElement);

            controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.maxPolarAngle = Math.PI / 2 - 0.02;
            controls.minDistance = 6;
            controls.maxDistance = 260;
            controls.target.set(10, 2, -2);
            controls.touches = {{
                ONE: THREE.TOUCH.ROTATE,
                TWO: THREE.TOUCH.DOLLY_PAN
            }};
            renderer.domElement.style.touchAction = "none";

            // Lighting
            const ambient = new THREE.AmbientLight(0xffffff, 0.52);
            scene.add(ambient);

            sunLight = new THREE.DirectionalLight(0xfffaed, 1.45);
            updateSunPosition(315);
            sunLight.castShadow = true;
            sunLight.shadow.mapSize.width = IS_MOBILE ? 2048 : 4096;
            sunLight.shadow.mapSize.height = IS_MOBILE ? 2048 : 4096;
            sunLight.shadow.camera.near = 10;
            sunLight.shadow.camera.far = 250;
            sunLight.shadow.camera.left = -WORLD_W * 0.62;
            sunLight.shadow.camera.right = WORLD_W * 0.62;
            sunLight.shadow.camera.top = WORLD_H * 0.62;
            sunLight.shadow.camera.bottom = -WORLD_H * 0.62;
            sunLight.shadow.bias = -0.0004;
            scene.add(sunLight);

            const hemiLight = new THREE.HemisphereLight(0x93c5fd, 0x1e293b, 0.45);
            scene.add(hemiLight);

            buildTerrainMesh();
            buildPedestalSkirts();
            buildPOIMarkers();

            setCameraView("valley", false);

            window.addEventListener("resize", onWindowResize);
            window.addEventListener("mousemove", onMouseMove);

            document.getElementById("exag-slider").addEventListener("input", (e) => {{
                currentExaggeration = parseFloat(e.target.value);
                document.getElementById("exag-val").textContent = currentExaggeration.toFixed(1) + "x";
                updateTerrainGeometry();
            }});

            document.getElementById("sun-slider").addEventListener("input", (e) => {{
                const deg = parseInt(e.target.value);
                let dir = "NW";
                if (deg >= 337 || deg < 23) dir = "N";
                else if (deg >= 23 && deg < 68) dir = "NE";
                else if (deg >= 68 && deg < 113) dir = "E";
                else if (deg >= 113 && deg < 158) dir = "SE";
                else if (deg >= 158 && deg < 203) dir = "S";
                else if (deg >= 203 && deg < 248) dir = "SW";
                else if (deg >= 248 && deg < 293) dir = "W";
                document.getElementById("sun-val").textContent = deg + "° " + dir;
                updateSunPosition(deg);
            }});

            // Preset Buttons
            document.getElementById("btn-valley").addEventListener("click", () => setCameraView("valley", true));
            document.getElementById("btn-central").addEventListener("click", () => setCameraView("central", true));
            document.getElementById("btn-lykens").addEventListener("click", () => setCameraView("lykens", true));
            document.getElementById("btn-gap").addEventListener("click", () => setCameraView("gap", true));
            document.getElementById("btn-mahantango").addEventListener("click", () => setCameraView("mahantango", true));
            document.getElementById("btn-topdown").addEventListener("click", () => setCameraView("topdown", true));
            document.getElementById("btn-south").addEventListener("click", () => setCameraView("south", true));
            document.getElementById("btn-confluence").addEventListener("click", () => setCameraView("confluence", true));

            // Map layer toggles
            Object.keys(layers).forEach(key => {{
                const btn = document.getElementById("lyr-" + key);
                btn.addEventListener("click", () => {{
                    layers[key] = !layers[key];
                    btn.classList.toggle("active", layers[key]);
                    if (key === "hamlets") setLabelFilter(labelFilter);
                    else composeMap();
                }});
            }});

            // Legend ticks from the actual DEM range
            const tickVals = [MIN_E, 600, (MIN_E + MAX_E) / 2, MAX_E];
            const tickNames = ["River", "Valleys", "", "Summit"];
            document.getElementById("legend-ticks").innerHTML = tickVals.map((v, i) =>
                "<span>" + Math.round(v).toLocaleString() + "ft" + (tickNames[i] ? " (" + tickNames[i] + ")" : "") + "</span>").join("");
            const lt = [0, (600 - MIN_E) / (MAX_E - MIN_E), 0.5, 0.72, 1].map(t => Math.max(0, Math.min(1, t)));
            document.querySelector(".legend-bar").style.background = "linear-gradient(to right," +
                lt.map(t => "#" + getElevationColor(MIN_E + t * (MAX_E - MIN_E)).getHexString() + " " + (t * 100).toFixed(0) + "%").join(",") + ")";
            document.getElementById("btn-regional").addEventListener("click", () => setCameraView("regional", true));

            // Label filter buttons
            document.getElementById("lbl-all").addEventListener("click", () => setLabelFilter("all"));
            document.getElementById("lbl-major").addEventListener("click", () => setLabelFilter("major"));
            document.getElementById("lbl-off").addEventListener("click", () => setLabelFilter("off"));

            // Other buttons
            document.getElementById("tour-btn").addEventListener("click", toggleTour);
            document.getElementById("wire-btn").addEventListener("click", toggleWireframe);
            document.getElementById("reset-btn").addEventListener("click", () => setCameraView("valley", true));

            // Regional gateways: fly to the map edge looking outward along the corridor
            const arrows = {{ South: "↓", North: "↑", East: "→", West: "←" }};
            const bearings = {{ South: 0, North: 180, East: 270, West: 90 }};
            const corrList = document.getElementById("corridor-list");
            (TERRAIN_DATA.border_corridors || []).forEach(cor => {{
                if (cor.lat === undefined) return;
                const item = document.createElement("div");
                item.className = "corridor-item";
                item.title = cor.desc;
                item.innerHTML = "<div><strong>" + cor.direction + ": " + cor.name + "</strong><br><span>" +
                    cor.route + " · " + cor.distance + "</span></div><span style=\\"font-size: 0.8rem;\\">" + (arrows[cor.direction] || "") + "</span>";
                item.addEventListener("click", () => {{
                    const v = viewFrom(cor.lat, cor.lon, 20, bearings[cor.direction] || 0, 36);
                    animateCameraTo(v.cam, v.target);
                }});
                corrList.appendChild(item);
            }});

            // Place search
            const dl = document.getElementById("place-list");
            const byName = {{}};
            TERRAIN_DATA.features.slice().sort((a, b) => a.name.localeCompare(b.name)).forEach(f => {{
                byName[f.name.toLowerCase()] = f;
                const o = document.createElement("option");
                o.value = f.name;
                o.label = f.type + (f.muni ? " · " + f.muni : "");
                dl.appendChild(o);
            }});
            const search = document.getElementById("place-search");
            const runSearch = () => {{
                const q = search.value.trim().toLowerCase();
                if (!q) return;
                const f = byName[q] || TERRAIN_DATA.features.find(x => x.name.toLowerCase().startsWith(q));
                if (f) {{
                    if (f.type === "hamlet" && !layers.hamlets) document.getElementById("lyr-hamlets").click();
                    flyToFeature(f);
                    openFeatureModal(f);
                    search.blur();
                }}
            }};
            search.addEventListener("change", runSearch);
            search.addEventListener("keydown", (e) => {{ if (e.key === "Enter") runSearch(); }});

            // Modal Handlers
            const closeModal = () => {{
                document.getElementById("feature-modal").style.display = "none";
            }};
            document.getElementById("modal-close-btn").addEventListener("click", closeModal);
            const modalXBtn = document.getElementById("modal-x-btn");
            if (modalXBtn) {{
                modalXBtn.addEventListener("click", closeModal);
            }}
            document.getElementById("modal-fly-btn").addEventListener("click", () => {{
                if (selectedPOI) {{
                    flyToFeature(selectedPOI);
                    closeModal();
                }}
            }});

            // Mobile default layout adaptation
            const isMobile = window.innerWidth <= 768 || window.innerHeight <= 500;
            if (isMobile) {{
                const titleCard = document.getElementById("title-card");
                if (titleCard) titleCard.classList.add("card-collapsed");

                const corridorsCard = document.getElementById("corridors-card");
                if (corridorsCard) corridorsCard.classList.add("card-collapsed");

                const legendCard = document.getElementById("legend-card");
                if (legendCard) legendCard.classList.add("card-collapsed");

                const controlsPanel = document.getElementById("controls-panel");
                if (controlsPanel) controlsPanel.classList.add("card-collapsed");

                setLabelFilter("major");
            }}

            setupHUDManager();
            updateControlsOpenState();
            animate();
        }}

        function updateSunPosition(deg) {{
            const rad = (deg * Math.PI) / 180;
            const dist = 90;
            sunLight.position.set(Math.cos(rad) * dist, 55, Math.sin(rad) * dist);
        }}

        function getElevationColor(e) {{
            const t = Math.max(0, Math.min(1, (e - MIN_E) / (MAX_E - MIN_E)));
            const color = new THREE.Color();

            if (t < 0.12) {{
                color.lerpColors(new THREE.Color(0x0f766e), new THREE.Color(0x15803d), t / 0.12);
            }} else if (t < 0.35) {{
                color.lerpColors(new THREE.Color(0x15803d), new THREE.Color(0x65a30d), (t - 0.12) / 0.23);
            }} else if (t < 0.58) {{
                color.lerpColors(new THREE.Color(0x65a30d), new THREE.Color(0xd97706), (t - 0.35) / 0.23);
            }} else if (t < 0.82) {{
                color.lerpColors(new THREE.Color(0xd97706), new THREE.Color(0x9a3412), (t - 0.58) / 0.24);
            }} else {{
                color.lerpColors(new THREE.Color(0x9a3412), new THREE.Color(0xf1f5f9), (t - 0.82) / 0.18);
            }}
            return color;
        }}

        function calcHeight(elevFt) {{
            const zNorm = (elevFt - MIN_E) / (MAX_E - MIN_E);
            return zNorm * BASE_RELIEF_UNIT * currentExaggeration;
        }}

        // Bilinear DEM sample at fractional grid (row, col)
        function sampleGrid(r, c) {{
            r = Math.max(0, Math.min(ROWS - 1.0001, r));
            c = Math.max(0, Math.min(COLS - 1.0001, c));
            const r0 = r | 0, c0 = c | 0, fr = r - r0, fc = c - c0;
            const i = r0 * COLS + c0;
            const top = ELEVF[i] + (ELEVF[i + 1] - ELEVF[i]) * fc;
            const bot = ELEVF[i + COLS] + (ELEVF[i + COLS + 1] - ELEVF[i + COLS]) * fc;
            return top + (bot - top) * fr;
        }}

        function sampleElev(lat, lon) {{
            return sampleGrid((B.lat_max - lat) / (B.lat_max - B.lat_min) * (ROWS - 1),
                              (lon - B.lon_min) / (B.lon_max - B.lon_min) * (COLS - 1));
        }}

        // ------------------------------------------------------------------
        // Painted map texture: hypsometric tint + slope shading (base layer),
        // 100-ft contours (cached layer), then vector overlays per toggle.
        // ------------------------------------------------------------------
        function buildMapLayers(maxTex) {{
            const W = Math.min(maxTex, IS_MOBILE ? 2048 : 4096);
            const H = Math.round(W * WORLD_H / WORLD_W);
            const makeCanvas = () => {{ const c = document.createElement("canvas"); c.width = W; c.height = H; return c; }};

            const lut = [];
            for (let i = 0; i < 256; i++) {{
                const col = getElevationColor(MIN_E + (i / 255) * (MAX_E - MIN_E));
                lut.push([col.r * 255, col.g * 255, col.b * 255]);
            }}

            baseLayer = makeCanvas();
            contourLayer = makeCanvas();
            const bctx = baseLayer.getContext("2d");
            const cctx = contourLayer.getContext("2d");
            const base = bctx.createImageData(W, H);
            const cont = cctx.createImageData(W, H);
            const bd = base.data, cd = cont.data;

            const INTERVAL = 100, INDEX = 500;
            const ry = (ROWS - 1) / (H - 1), cx = (COLS - 1) / (W - 1);
            const cellM = (SIZE_KM[0] * 1000) / (COLS - 1);

            for (let y = 0; y < H; y++) {{
                const r = y * ry;
                for (let x = 0; x < W; x++) {{
                    const c = x * cx;
                    const e = sampleGrid(r, c);
                    const p = y * W + x;

                    // slope shade: darken steep flanks, lift flats (direction-free so it works with any sun angle)
                    const dx = sampleGrid(r, c + 0.6) - sampleGrid(r, c - 0.6);
                    const dy = sampleGrid(r + 0.6, c) - sampleGrid(r - 0.6, c);
                    const gradFt = Math.sqrt(dx * dx + dy * dy) / 1.2;          // ft per grid cell
                    const slope = gradFt * 0.3048 / cellM;
                    const shade = 1.06 - Math.min(0.32, slope * 0.9);

                    // antialiased contours: pixel distance to the nearest contour line
                    const gradPx = Math.max(1e-4, gradFt * cx);                  // ft per texture pixel
                    const level = Math.round(e / INTERVAL) * INTERVAL;
                    const distPx = Math.abs(e - level) / gradPx;
                    const isIndex = level % INDEX === 0;
                    const spacingPx = INTERVAL / gradPx;                        // gap between neighbouring lines
                    const halfW = isIndex ? 1.3 : 0.75;
                    let a = Math.max(0, Math.min(1, halfW + 0.5 - distPx));
                    if (!isIndex) a *= Math.max(0, Math.min(1, (spacingPx - 3) / 4)); // fade where lines crowd
                    if (a > 0) {{
                        cd[p * 4] = isIndex ? 30 : 63;
                        cd[p * 4 + 1] = isIndex ? 18 : 42;
                        cd[p * 4 + 2] = isIndex ? 5 : 20;
                        cd[p * 4 + 3] = a * (isIndex ? 190 : 110);
                    }}

                    const t = Math.max(0, Math.min(255, Math.round((e - MIN_E) / (MAX_E - MIN_E) * 255)));
                    const col = lut[t];
                    bd[p * 4] = col[0] * shade;
                    bd[p * 4 + 1] = col[1] * shade;
                    bd[p * 4 + 2] = col[2] * shade;
                    bd[p * 4 + 3] = 255;
                }}
            }}
            bctx.putImageData(base, 0, 0);
            cctx.putImageData(cont, 0, 0);

            mapCanvas = makeCanvas();
            mapCtx = mapCanvas.getContext("2d");
            mapTexture = new THREE.CanvasTexture(mapCanvas);
            mapTexture.anisotropy = renderer.capabilities.getMaxAnisotropy();
            composeMap();
        }}

        function toPx(lon, lat) {{
            return [(lon - B.lon_min) / (B.lon_max - B.lon_min) * mapCanvas.width,
                    (B.lat_max - lat) / (B.lat_max - B.lat_min) * mapCanvas.height];
        }}

        function tracePath(ctx, p, close) {{
            for (let i = 0; i < p.length; i += 2) {{
                const [x, y] = toPx(p[i], p[i + 1]);
                if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }}
            if (close) ctx.closePath();
        }}

        function strokeAll(ctx, items, width, color, dash) {{
            ctx.beginPath();
            items.forEach(it => tracePath(ctx, it.p, false));
            ctx.lineWidth = width;
            ctx.strokeStyle = color;
            ctx.setLineDash(dash || []);
            ctx.stroke();
            ctx.setLineDash([]);
        }}

        const ROAD_STYLE = {{
            motorway: {{ w: 7.5, fill: "#ef4444", rank: 5 }},
            trunk:    {{ w: 6.5, fill: "#f97316", rank: 4 }},
            primary:  {{ w: 5.5, fill: "#fb923c", rank: 3 }},
            secondary:{{ w: 4.2, fill: "#facc15", rank: 2 }},
            tertiary: {{ w: 2.8, fill: "#fde68a", rank: 1 }}
        }};

        function composeMap() {{
            if (!mapCtx) return;
            const ctx = mapCtx;
            const k = mapCanvas.width / 4096; // line widths are authored for a 4096px texture
            ctx.lineJoin = "round";
            ctx.lineCap = "round";
            ctx.drawImage(baseLayer, 0, 0);
            if (layers.contours) ctx.drawImage(contourLayer, 0, 0);

            if (layers.water) {{
                ctx.fillStyle = "#1d6fb8";
                OVL.water.forEach(w => {{
                    ctx.beginPath();
                    w.rings.forEach(r => tracePath(ctx, r, true));
                    ctx.fill("evenodd");
                }});
                strokeAll(ctx, OVL.streams.filter(s => !s.n), 1.6 * k, "rgba(56,189,248,0.75)");
                strokeAll(ctx, OVL.streams.filter(s => s.n && s.k !== "river"), 2.8 * k, "#38bdf8");
                strokeAll(ctx, OVL.streams.filter(s => s.k === "river"), 5 * k, "#1d6fb8");
            }}

            if (layers.bounds) {{
                strokeAll(ctx, OVL.boundaries.filter(b => b.lvl === 8), 2.2 * k, "rgba(226,232,240,0.55)", [10 * k, 7 * k]);
                strokeAll(ctx, OVL.boundaries.filter(b => b.lvl === 6), 7 * k, "rgba(192,132,252,0.35)");
                strokeAll(ctx, OVL.boundaries.filter(b => b.lvl === 6), 3 * k, "#c084fc", [18 * k, 9 * k]);
            }}

            if (layers.rail) {{
                strokeAll(ctx, OVL.rails, 4 * k, "#1e293b");
                strokeAll(ctx, OVL.rails, 2 * k, "#e2e8f0", [10 * k, 10 * k]);
            }}

            if (layers.roads) {{
                const order = Object.keys(ROAD_STYLE).sort((a, b) => ROAD_STYLE[a].rank - ROAD_STYLE[b].rank);
                order.forEach(cls => {{
                    const s = ROAD_STYLE[cls];
                    strokeAll(ctx, OVL.roads.filter(r => r.c === cls), (s.w + 2.4) * k, "rgba(15,23,42,0.85)");
                }});
                order.forEach(cls => {{
                    const s = ROAD_STYLE[cls];
                    strokeAll(ctx, OVL.roads.filter(r => r.c === cls), s.w * k, s.fill);
                }});
                drawRouteShields(ctx, k);
            }}
            if (mapTexture) mapTexture.needsUpdate = true;
        }}

        // Route shields ("US 209", "PA 147") placed along each numbered route, spaced apart
        function drawRouteShields(ctx, k) {{
            const placed = [];
            const byRef = {{}};
            OVL.roads.forEach(r => {{
                if (!r.r) return;
                r.r.split(";").forEach(ref => {{
                    ref = ref.trim();
                    if (!/^(US|PA|I)[ -]/.test(ref)) return;
                    (byRef[ref] = byRef[ref] || []).push(r);
                }});
            }});
            ctx.font = "bold " + Math.round(17 * k) + "px Segoe UI, Arial, sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            Object.keys(byRef).forEach(ref => {{
                const ways = byRef[ref].slice().sort((a, b) => b.p.length - a.p.length);
                let count = 0;
                for (const w of ways) {{
                    if (count >= 4) break;
                    const mid = (Math.floor(w.p.length / 4)) * 2;
                    const [x, y] = toPx(w.p[mid], w.p[mid + 1]);
                    if (x < 30 || y < 20 || x > mapCanvas.width - 30 || y > mapCanvas.height - 20) continue;
                    if (placed.some(p => Math.hypot(p[0] - x, p[1] - y) < 380 * k)) continue;
                    placed.push([x, y]);
                    count++;
                    const label = ref.replace(" ", "-");
                    const tw = ctx.measureText(label).width + 14 * k;
                    const th = 23 * k;
                    const isUS = ref.startsWith("US") || ref.startsWith("I");
                    ctx.fillStyle = isUS ? "#f8fafc" : "#1e3a8a";
                    ctx.strokeStyle = isUS ? "#0f172a" : "#facc15";
                    ctx.lineWidth = 2 * k;
                    ctx.beginPath();
                    ctx.rect(x - tw / 2, y - th / 2, tw, th);
                    ctx.fill();
                    ctx.stroke();
                    ctx.fillStyle = isUS ? "#0f172a" : "#facc15";
                    ctx.fillText(label, x, y + 1);
                }}
            }});
        }}

        function buildTerrainMesh() {{
            const geom = new THREE.PlaneGeometry(WORLD_W, WORLD_H, COLS - 1, ROWS - 1);
            geom.rotateX(-Math.PI / 2);

            const pos = geom.attributes.position;
            for (let i = 0; i < pos.count; i++) {{
                pos.setY(i, calcHeight(ELEVF[i]));
            }}
            geom.computeVertexNormals();

            buildMapLayers(renderer.capabilities.maxTextureSize);

            const mat = new THREE.MeshStandardMaterial({{
                map: mapTexture,
                roughness: 0.86,
                metalness: 0.02,
                flatShading: false
            }});

            terrainMesh = new THREE.Mesh(geom, mat);
            terrainMesh.receiveShadow = true;
            terrainMesh.castShadow = true;
            scene.add(terrainMesh);

            const wireMat = new THREE.MeshBasicMaterial({{
                color: 0x38bdf8,
                wireframe: true,
                transparent: true,
                opacity: 0.18
            }});
            wireframeMesh = new THREE.Mesh(geom, wireMat);
            wireframeMesh.visible = false;
            scene.add(wireframeMesh);
        }}

        function buildPedestalSkirts() {{
            baseSkirtGroup = new THREE.Group();
            skirtGeoms = [];

            const skirtMat = new THREE.MeshStandardMaterial({{
                color: 0x111827,
                roughness: 0.95,
                metalness: 0.05,
                side: THREE.DoubleSide
            }});

            const nGeom = createEdgeSkirtGeometry(COLS, (c) => {{
                const x = ((c / (COLS - 1)) - 0.5) * WORLD_W;
                const y = calcHeight(ELEV[0][c]);
                const z = -WORLD_H * 0.5;
                return [x, y, z];
            }});
            baseSkirtGroup.add(new THREE.Mesh(nGeom, skirtMat));
            skirtGeoms.push({{ geom: nGeom, type: "north" }});

            const sGeom = createEdgeSkirtGeometry(COLS, (c) => {{
                const x = ((c / (COLS - 1)) - 0.5) * WORLD_W;
                const y = calcHeight(ELEV[ROWS - 1][c]);
                const z = WORLD_H * 0.5;
                return [x, y, z];
            }});
            baseSkirtGroup.add(new THREE.Mesh(sGeom, skirtMat));
            skirtGeoms.push({{ geom: sGeom, type: "south" }});

            const wGeom = createEdgeSkirtGeometry(ROWS, (r) => {{
                const x = -WORLD_W * 0.5;
                const y = calcHeight(ELEV[r][0]);
                const z = ((r / (ROWS - 1)) - 0.5) * WORLD_H;
                return [x, y, z];
            }});
            baseSkirtGroup.add(new THREE.Mesh(wGeom, skirtMat));
            skirtGeoms.push({{ geom: wGeom, type: "west" }});

            const eGeom = createEdgeSkirtGeometry(ROWS, (r) => {{
                const x = WORLD_W * 0.5;
                const y = calcHeight(ELEV[r][COLS - 1]);
                const z = ((r / (ROWS - 1)) - 0.5) * WORLD_H;
                return [x, y, z];
            }});
            baseSkirtGroup.add(new THREE.Mesh(eGeom, skirtMat));
            skirtGeoms.push({{ geom: eGeom, type: "east" }});

            const baseGeom = new THREE.PlaneGeometry(WORLD_W, WORLD_H);
            baseGeom.rotateX(Math.PI / 2);
            baseGeom.translate(0, PEDESTAL_BASE_Y, 0);
            baseSkirtGroup.add(new THREE.Mesh(baseGeom, skirtMat));

            scene.add(baseSkirtGroup);
        }}

        function createEdgeSkirtGeometry(count, coordFn) {{
            const geom = new THREE.BufferGeometry();
            const positions = new Float32Array(count * 2 * 3);
            const indices = [];

            for (let i = 0; i < count; i++) {{
                const [x, yTop, z] = coordFn(i);
                positions[i * 6 + 0] = x;
                positions[i * 6 + 1] = yTop;
                positions[i * 6 + 2] = z;
                positions[i * 6 + 3] = x;
                positions[i * 6 + 4] = PEDESTAL_BASE_Y;
                positions[i * 6 + 5] = z;

                if (i < count - 1) {{
                    const t0 = i * 2;
                    const b0 = i * 2 + 1;
                    const t1 = (i + 1) * 2;
                    const b1 = (i + 1) * 2 + 1;
                    indices.push(t0, b0, t1);
                    indices.push(t1, b0, b1);
                }}
            }}

            geom.setAttribute("position", new THREE.BufferAttribute(positions, 3));
            geom.setIndex(indices);
            geom.computeVertexNormals();
            return geom;
        }}

        function updateTerrainGeometry() {{
            const pos = terrainMesh.geometry.attributes.position;
            for (let i = 0; i < pos.count; i++) {{
                const r = Math.floor(i / COLS);
                const c = i % COLS;
                const e = ELEV[r][c];
                pos.setY(i, calcHeight(e));
            }}
            pos.needsUpdate = true;
            terrainMesh.geometry.computeVertexNormals();

            skirtGeoms.forEach(item => {{
                const p = item.geom.attributes.position;
                if (item.type === "north") {{
                    for (let c = 0; c < COLS; c++) p.setY(c * 2, calcHeight(ELEV[0][c]));
                }} else if (item.type === "south") {{
                    for (let c = 0; c < COLS; c++) p.setY(c * 2, calcHeight(ELEV[ROWS - 1][c]));
                }} else if (item.type === "west") {{
                    for (let r = 0; r < ROWS; r++) p.setY(r * 2, calcHeight(ELEV[r][0]));
                }} else if (item.type === "east") {{
                    for (let r = 0; r < ROWS; r++) p.setY(r * 2, calcHeight(ELEV[r][COLS - 1]));
                }}
                p.needsUpdate = true;
                item.geom.computeVertexNormals();
            }});

            pois.forEach(p => {{
                const worldPos = latLonToWorld(p.data.lat, p.data.lon, p.data.elev_ft);
                p.pinMesh.position.set(worldPos.x, worldPos.y, worldPos.z);
                p.currentWorldY = worldPos.y;
            }});
        }}

        function latLonToWorld(lat, lon, elevFt) {{
            const u = (lon - TERRAIN_DATA.bounds.lon_min) / (TERRAIN_DATA.bounds.lon_max - TERRAIN_DATA.bounds.lon_min);
            const v = (TERRAIN_DATA.bounds.lat_max - lat) / (TERRAIN_DATA.bounds.lat_max - TERRAIN_DATA.bounds.lat_min);

            const x = (u - 0.5) * WORLD_W;
            const z = (v - 0.5) * WORLD_H;
            const y = calcHeight(elevFt);

            return new THREE.Vector3(x, y, z);
        }}

        function buildPOIMarkers() {{
            const container = document.getElementById("poi-container");
            container.innerHTML = "";
            pois = [];

            TERRAIN_DATA.features.forEach(feat => {{
                const worldPos = latLonToWorld(feat.lat, feat.lon, feat.elev_ft);

                const pinGroup = new THREE.Group();
                pinGroup.position.set(worldPos.x, worldPos.y, worldPos.z);

                // [pin colour, label class, tag text, tag class, priority (1 = wins collisions)]
                const STYLE = {{
                    borough:  [0xf59e0b, "borough", "BOROUGH", "bor", 2],
                    village:  [0x38bdf8, "village", "VILLAGE", "vil", 3],
                    hamlet:   [0x94a3b8, "hamlet", "", "ham", 6],
                    mountain: [0xf97316, "mountain", "RIDGE", "geo", 2],
                    peak:     [0xfb923c, "peak", "PEAK", "geo", 4],
                    gap:      [0x06b6d4, "valley", "GAP", "geo", 4],
                    valley:   [0x06b6d4, "valley", "VALLEY", "geo", 1],
                    river:    [0x0284c7, "river", "RIVER", "wat", 1],
                    stream:   [0x22d3ee, "stream", "CREEK", "wat", 5],
                    park:     [0x84cc16, "park", "PUBLIC LAND", "cul", 5],
                    landmark: [0x84cc16, "landmark", "LANDMARK", "cul", 5]
                }};
                let [pinColor, badgeClass, tagText, tagClass, priority] = STYLE[feat.type] || STYLE.village;
                if (feat.category === "geomorphic") priority = 1;
                else if (feat.type === "mountain" && !/Mountain$/.test(feat.name)) priority = 4; // minor "... Ridge"
                if (feat.type === "mountain" && feat.name.includes("Mahantango")) {{
                    pinColor = 0xef4444;
                    badgeClass = "mountain-north";
                }}
                if (feat.type === "river" && feat.category === "geomorphic" && /Gap/.test(feat.name)) tagText = "GAP";

                const needleH = feat.type === "borough" ? 1.5 : feat.type === "hamlet" ? 0.55 : 1.05;
                const pinGeom = new THREE.CylinderGeometry(0.06, 0.06, needleH, 6);
                pinGeom.translate(0, needleH * 0.5, 0);
                const pinMat = new THREE.MeshBasicMaterial({{ color: pinColor }});
                const pinMesh = new THREE.Mesh(pinGeom, pinMat);
                pinGroup.add(pinMesh);

                const orbRadius = feat.type === "borough" ? 0.3 : feat.type === "hamlet" ? 0.12 : 0.2;
                const orbGeom = new THREE.SphereGeometry(orbRadius, 12, 12);
                const orbMat = new THREE.MeshBasicMaterial({{ color: feat.type === "borough" ? 0xffffff : 0xffffff }});
                const orbMesh = new THREE.Mesh(orbGeom, orbMat);
                orbMesh.position.set(0, needleH, 0);
                pinGroup.add(orbMesh);

                const discGeom = new THREE.RingGeometry(0.08, feat.type === "hamlet" ? 0.18 : 0.32, 16);
                discGeom.rotateX(-Math.PI / 2);
                const discMat = new THREE.MeshBasicMaterial({{ color: pinColor, side: THREE.DoubleSide, transparent: true, opacity: 0.6 }});
                const discMesh = new THREE.Mesh(discGeom, discMat);
                discMesh.position.set(0, 0.02, 0);
                pinGroup.add(discMesh);

                scene.add(pinGroup);

                const el = document.createElement("div");
                el.className = "poi-label " + badgeClass;
                if (feat.type === "hamlet") {{
                    el.innerHTML = feat.name;
                }} else {{
                    const sub = (feat.type === "stream" || feat.type === "river" || feat.type === "park") ? "" :
                        "<br><span style=\\"font-size:0.65rem;opacity:0.85;font-family:monospace;\\">" + feat.elev_ft.toLocaleString() + " ft AMSL</span>";
                    el.innerHTML = "<strong>" + feat.name + "</strong><span class=\\"tag-pill " + tagClass + "\\">" + tagText + "</span>" + sub;
                }}

                el.addEventListener("click", (e) => {{
                    e.stopPropagation();
                    openFeatureModal(feat);
                }});

                container.appendChild(el);

                pois.push({{
                    data: feat,
                    worldX: worldPos.x,
                    worldZ: worldPos.z,
                    currentWorldY: worldPos.y,
                    pinMesh: pinGroup,
                    needleH: needleH,
                    domElement: el,
                    priority: priority,
                    isMajor: (feat.type === "borough" || feat.type === "mountain" || feat.type === "valley" ||
                              (feat.type === "river") || feat.category === "geomorphic"),
                    isHamlet: feat.type === "hamlet",
                    labelW: 0,
                    labelH: 0,
                    screenX: 0,
                    screenY: 0
                }});
            }});
        }}

        function setLabelFilter(mode) {{
            labelFilter = mode;
            ["all", "major", "off"].forEach(m => {{
                document.getElementById("lbl-" + m).classList.toggle("active", m === mode);
            }});

            pois.forEach(p => {{
                const show = mode === "off" ? false : mode === "major" ? p.isMajor : (!p.isHamlet || layers.hamlets);
                p.pinMesh.visible = show;
                p.domElement.style.display = show ? "block" : "none";
            }});
        }}

        function isPoiEnabled(p) {{
            if (labelFilter === "off") return false;
            if (labelFilter === "major") return p.isMajor;
            return !p.isHamlet || layers.hamlets;
        }}

        function openFeatureModal(feat) {{
            selectedPOI = feat;
            document.getElementById("modal-name").firstChild.textContent = feat.name + " ";
            const badge = document.getElementById("modal-type-badge");
            badge.textContent = feat.type.toUpperCase();
            badge.className = "tag-pill " + ({{ borough: "bor", village: "vil", hamlet: "ham", stream: "wat", river: "wat", park: "cul", landmark: "cul" }}[feat.type] || "geo");
            document.getElementById("modal-elev").textContent = "Elevation: " + feat.elev_ft.toLocaleString() + " ft AMSL (" + Math.round(feat.elev_ft * 0.3048) + " m)";
            const placeLine = [feat.muni, feat.county].filter(Boolean).join(", ");
            document.getElementById("modal-place").textContent = placeLine;
            document.getElementById("modal-place").style.display = placeLine ? "block" : "none";
            document.getElementById("modal-desc").textContent = feat.desc + " [Coordinates: " + feat.lat.toFixed(4) + "°N, " + Math.abs(feat.lon).toFixed(4) + "°W]";
            document.getElementById("feature-modal").style.display = "block";
        }}

        function flyToFeature(feat) {{
            const worldPos = latLonToWorld(feat.lat, feat.lon, feat.elev_ft);
            const v = viewFrom(feat.lat, feat.lon, feat.type === "hamlet" ? 9 : 15, 200, 32);
            animateCameraTo(v.cam, v.target);
        }}

        // Camera placed `dist` world units from a lat/lon target, on compass bearing `bearingDeg`
        // (direction from target to camera, 0 = north), `pitchDeg` above the horizon.
        function viewFrom(lat, lon, dist, bearingDeg, pitchDeg) {{
            const t = latLonToWorld(lat, lon, sampleElev(lat, lon));
            const b = bearingDeg * Math.PI / 180, p = pitchDeg * Math.PI / 180;
            const h = Math.cos(p) * dist;
            const cam = new THREE.Vector3(t.x + Math.sin(b) * h, t.y + Math.sin(p) * dist, t.z - Math.cos(b) * h);
            return {{ cam, target: t }};
        }}

        function updatePOIScreens() {{
            if (labelFilter === "off") return;

            const tempV = new THREE.Vector3();
            const visiblePois = [];
            const hamletRange2 = 30 * 30;

            pois.forEach(p => {{
                if (!isPoiEnabled(p)) {{
                    p.domElement.style.display = "none";
                    return;
                }}
                if (p.isHamlet) {{
                    const dx = camera.position.x - p.worldX, dz = camera.position.z - p.worldZ, dy = camera.position.y - p.currentWorldY;
                    const near = dx * dx + dy * dy + dz * dz < hamletRange2;
                    p.pinMesh.visible = near;
                    if (!near) {{
                        p.domElement.style.display = "none";
                        return;
                    }}
                }}

                tempV.set(p.worldX, p.currentWorldY + p.needleH + 0.35, p.worldZ);
                tempV.project(camera);

                if (tempV.z > 1.0 || tempV.x < -1.05 || tempV.x > 1.05 || tempV.y < -1.05 || tempV.y > 1.05) {{
                    p.domElement.style.display = "none";
                    return;
                }}

                p.screenX = (tempV.x * 0.5 + 0.5) * window.innerWidth;
                p.screenY = (-(tempV.y * 0.5) + 0.5) * window.innerHeight;
                p.camDist = tempV.z;
                visiblePois.push(p);
            }});

            // Smart Screen-space Collision Avoidance
            visiblePois.sort((a, b) => (a.priority - b.priority) || (a.camDist - b.camDist));

            const isSmallScreen = window.innerWidth <= 768;
            const boxW = isSmallScreen ? 84 : 110;
            const boxH = isSmallScreen ? 24 : 32;

            const placedBoxes = [];
            visiblePois.forEach(p => {{
                if (!p.labelW && p.domElement.style.display !== "none") {{
                    p.labelW = p.domElement.offsetWidth;
                    p.labelH = p.domElement.offsetHeight;
                }}
                const labelW = p.labelW || boxW;
                const labelH = p.labelH || boxH;
                const halfW = labelW * 0.5;
                const clampedX = Math.max(halfW + 4, Math.min(window.innerWidth - halfW - 4, p.screenX));
                const clampedY = Math.max(labelH + 4, Math.min(window.innerHeight - 4, p.screenY));

                const x0 = clampedX - halfW;
                const y0 = clampedY - labelH;
                const x1 = x0 + labelW;
                const y1 = clampedY;

                let collides = false;
                for (let b of placedBoxes) {{
                    if (!(x1 < b.x0 || x0 > b.x1 || y1 < b.y0 || y0 > b.y1)) {{
                        collides = true;
                        break;
                    }}
                }}

                if (collides && p.priority > 1) {{
                    p.domElement.style.display = "none";
                }} else {{
                    p.domElement.style.display = "block";
                    p.domElement.style.left = clampedX + "px";
                    p.domElement.style.top = clampedY + "px";
                    placedBoxes.push({{ x0, y0, x1, y1 }});
                }}
            }});
        }}

        function setCameraView(preset, animated = true) {{
            isTouring = false;
            document.getElementById("tour-btn").classList.remove("active");
            document.getElementById("tour-btn").textContent = "Tour Orbit";

            const PRESETS = {{
                // [lat, lon, distance, bearing from target to camera, pitch]
                valley:     [40.590, -76.790, 40, 252, 17],   // down Lykens Valley looking ENE
                central:    [40.590, -76.810, 22, 190, 32],   // Berrysburg / Elizabethville
                lykens:     [40.580, -76.650, 22, 205, 30],   // Lykens, Wiconisco, Williamstown, Tower City
                gap:        [40.545, -76.960, 20, 262, 22],   // Millersburg / Liverpool river gap
                mahantango: [40.650, -76.790, 24, 345, 30],   // Pillow, Klingerstown, Dalmatia
                south:      [40.465, -76.920, 24, 225, 26],   // Halifax, Peters & Berry Mtn gaps
                confluence: [40.410, -77.010, 18, 240, 30],   // Juniata mouth, Duncannon, Clarks Ferry
                regional:   [40.575, -76.770, 112, 195, 44],
                topdown:    [40.575, -76.770, 118, 180, 89.5]
            }};
            Object.keys(PRESETS).forEach(p => {{
                const el = document.getElementById("btn-" + p);
                if (el) el.classList.toggle("active", p === preset);
            }});

            const cfg = PRESETS[preset] || PRESETS.valley;
            const v = viewFrom(cfg[0], cfg[1], cfg[2], cfg[3], cfg[4]);
            const camPos = v.cam, targetPos = v.target;

            if (animated) {{
                animateCameraTo(camPos, targetPos);
            }} else {{
                camera.position.copy(camPos);
                controls.target.copy(targetPos);
                controls.update();
            }}
        }}

        function animateCameraTo(camPos, targetPos) {{
            camStartPos.copy(camera.position);
            camEndPos.copy(camPos);
            targetStartPos.copy(controls.target);
            targetEndPos.copy(targetPos);
            camTransitionProgress = 0;
            isCamTransitioning = true;
        }}

        let isPinned = false;
        let isHudVisible = true;
        let isHoveringHUD = false;
        let isInteractingCanvas = false;
        let autoHideTimer = null;
        let probeTimer = null;
        const HIDE_TIMEOUT_MS = 4000;

        function updateControlsOpenState() {{
            const controlsPanel = document.getElementById("controls-panel");
            const isExpanded = controlsPanel && !controlsPanel.classList.contains("card-collapsed");
            document.body.classList.toggle("controls-expanded", !!isExpanded);
        }}

        function showHUD() {{
            isHudVisible = true;
            document.body.classList.remove("hud-hidden");
            if (window.innerWidth <= 768 || window.innerHeight <= 500) {{
                const controlsPanel = document.getElementById("controls-panel");
                if (controlsPanel) controlsPanel.classList.remove("card-collapsed");
            }}
            updateControlsOpenState();
            resetAutoHideTimer();
        }}

        function hideHUD(force = false) {{
            const modal = document.getElementById("feature-modal");
            const modalOpen = modal && modal.style.display === "block";
            if ((isPinned || modalOpen) && !force) return;
            isHudVisible = false;
            document.body.classList.add("hud-hidden");
            updateControlsOpenState();
            if (autoHideTimer) {{
                clearTimeout(autoHideTimer);
                autoHideTimer = null;
            }}
        }}

        function toggleHUD() {{
            if (isHudVisible) {{
                hideHUD(true);
            }} else {{
                showHUD();
            }}
        }}

        function togglePin() {{
            isPinned = !isPinned;
            const pinBtn = document.getElementById("pin-btn");
            const pinText = document.getElementById("pin-text");
            if (isPinned) {{
                pinBtn.classList.add("pinned");
                pinText.textContent = "Pinned";
                pinBtn.title = "Pinned: Controls stay visible. Click to unpin.";
                showHUD();
            }} else {{
                pinBtn.classList.remove("pinned");
                pinText.textContent = "Auto-Hide";
                pinBtn.title = "Auto-Hide active: Controls hide when inactive or orbiting. Click to pin.";
                resetAutoHideTimer();
            }}
        }}

        function resetAutoHideTimer() {{
            if (autoHideTimer) {{
                clearTimeout(autoHideTimer);
                autoHideTimer = null;
            }}
            const isMobile = window.innerWidth <= 768 || window.innerHeight <= 500;
            if (isMobile || isPinned || isHoveringHUD || isInteractingCanvas || !isHudVisible) return;
            autoHideTimer = setTimeout(() => {{
                hideHUD();
            }}, HIDE_TIMEOUT_MS);
        }}

        function setupHUDManager() {{
            // Floating toggle button
            const hudToggle = document.getElementById("floating-hud-toggle");
            hudToggle.addEventListener("click", (e) => {{
                e.stopPropagation();
                showHUD();
            }});
            hudToggle.addEventListener("touchstart", (e) => {{
                e.stopPropagation();
            }}, {{ passive: true }});

            // Panel header buttons
            document.getElementById("pin-btn").addEventListener("click", (e) => {{
                e.stopPropagation();
                togglePin();
            }});
            document.getElementById("hud-hide-btn").addEventListener("click", (e) => {{
                e.stopPropagation();
                hideHUD(true);
            }});

            // Card collapse toggles
            const setupCollapse = (btnId, cardId) => {{
                const btn = document.getElementById(btnId);
                const card = document.getElementById(cardId);
                if (btn && card) {{
                    btn.addEventListener("click", (e) => {{
                        e.stopPropagation();
                        card.classList.toggle("card-collapsed");
                        const isMobile = window.innerWidth <= 768 || window.innerHeight <= 500;
                        if (cardId === "controls-panel") {{
                            updateControlsOpenState();
                        }} else if (cardId === "title-card" && !card.classList.contains("card-collapsed") && isMobile) {{
                            const cc = document.getElementById("corridors-card");
                            if (cc) cc.classList.add("card-collapsed");
                        }} else if (cardId === "corridors-card" && !card.classList.contains("card-collapsed") && isMobile) {{
                            const tc = document.getElementById("title-card");
                            if (tc) tc.classList.add("card-collapsed");
                        }} else if (cardId === "legend-card" && !card.classList.contains("card-collapsed") && isMobile) {{
                            const cp = document.getElementById("controls-panel");
                            if (cp) {{
                                cp.classList.add("card-collapsed");
                                updateControlsOpenState();
                            }}
                        }}
                    }});
                }}
            }};
            setupCollapse("toggle-controls-btn", "controls-panel");
            setupCollapse("toggle-title-btn", "title-card");
            setupCollapse("toggle-corridors-btn", "corridors-card");
            setupCollapse("toggle-legend-btn", "legend-card");

            // Header-wide tap toggle for cards (comfortable touch targets)
            const setupHeaderToggle = (panelId) => {{
                const panel = document.getElementById(panelId);
                if (!panel) return;
                const header = panel.querySelector(".panel-header") || panel.querySelector(".corridor-title") || panel.querySelector(".legend-title");
                if (header) {{
                    header.style.cursor = "pointer";
                    header.addEventListener("click", (e) => {{
                        if (e.target.closest("#pin-btn") || e.target.closest("#hud-hide-btn") || e.target.closest(".card-collapse-btn")) return;
                        panel.classList.toggle("card-collapsed");
                        const isMobile = window.innerWidth <= 768 || window.innerHeight <= 500;
                        if (panelId === "controls-panel") {{
                            updateControlsOpenState();
                        }} else if (panelId === "legend-card" && !panel.classList.contains("card-collapsed") && isMobile) {{
                            const cp = document.getElementById("controls-panel");
                            if (cp && !cp.classList.contains("card-collapsed")) {{
                                cp.classList.add("card-collapsed");
                                updateControlsOpenState();
                            }}
                        }} else if (panelId === "corridors-card" && !panel.classList.contains("card-collapsed") && isMobile) {{
                            const tc = document.getElementById("title-card");
                            if (tc) tc.classList.add("card-collapsed");
                        }}
                    }});
                }}
            }};
            setupHeaderToggle("controls-panel");
            setupHeaderToggle("corridors-card");
            setupHeaderToggle("legend-card");

            const titleCard = document.getElementById("title-card");
            if (titleCard) {{
                const titleH1 = titleCard.querySelector("h1");
                if (titleH1) {{
                    titleH1.style.cursor = "pointer";
                    titleH1.addEventListener("click", (e) => {{
                        if (e.target.tagName === "BUTTON" || e.target.closest("button")) return;
                        titleCard.classList.toggle("card-collapsed");
                        if (!titleCard.classList.contains("card-collapsed") && (window.innerWidth <= 768 || window.innerHeight <= 500)) {{
                            const cc = document.getElementById("corridors-card");
                            if (cc) cc.classList.add("card-collapsed");
                        }}
                    }});
                }}
            }}

            // Prevent auto-hiding while cursor or finger is inside any control panel
            const hudCards = document.querySelectorAll(".controls-panel, .corridors-card, .legend-card, .title-badge, #feature-modal, #floating-hud-toggle");
            hudCards.forEach(card => {{
                card.addEventListener("mouseenter", () => {{
                    isHoveringHUD = true;
                    if (autoHideTimer) {{
                        clearTimeout(autoHideTimer);
                        autoHideTimer = null;
                    }}
                }});
                card.addEventListener("mouseleave", () => {{
                    isHoveringHUD = false;
                    if (isHudVisible) {{
                        resetAutoHideTimer();
                    }}
                }});
                card.addEventListener("touchstart", (e) => {{
                    e.stopPropagation();
                    isHoveringHUD = true;
                    if (autoHideTimer) {{
                        clearTimeout(autoHideTimer);
                        autoHideTimer = null;
                    }}
                }}, {{ passive: true }});
                card.addEventListener("pointerdown", (e) => {{
                    e.stopPropagation();
                }});
            }});

            // Detect user interaction with 3D canvas / OrbitControls
            controls.addEventListener("start", () => {{
                isInteractingCanvas = true;
                const probe = document.getElementById("probe-card");
                if (probe) probe.style.display = "none";
                if (!isPinned) {{
                    hideHUD();
                }}
            }});

            controls.addEventListener("end", () => {{
                isInteractingCanvas = false;
            }});

            window.addEventListener("pointerup", () => {{
                isInteractingCanvas = false;
            }});
            window.addEventListener("mouseup", () => {{
                isInteractingCanvas = false;
            }});

            // Mouse wheel zooming on canvas
            renderer.domElement.addEventListener("wheel", () => {{
                const probe = document.getElementById("probe-card");
                if (probe) probe.style.display = "none";
                if (!isPinned && isHudVisible) {{
                    hideHUD();
                }}
            }}, {{ passive: true }});

            // Pointer down on canvas
            renderer.domElement.addEventListener("pointerdown", () => {{
                const modal = document.getElementById("feature-modal");
                if (modal && modal.style.display === "block") {{
                    modal.style.display = "none";
                }}
                if (!isPinned && isHudVisible) {{
                    hideHUD();
                }}
            }});

            // Mouse movement resets timer only when HUD is currently visible and not interacting
            window.addEventListener("mousemove", (e) => {{
                if (isHudVisible && !isInteractingCanvas && !isHoveringHUD) {{
                    resetAutoHideTimer();
                }}
            }});

            // Touch events on mobile/touchscreen outside HUD
            renderer.domElement.addEventListener("touchstart", () => {{
                if (!isPinned && isHudVisible) {{
                    hideHUD();
                }}
            }}, {{ passive: true }});

            // Keyboard shortcut 'H' or 'C' to toggle HUD, 'P' to toggle Pin, Escape to close
            window.addEventListener("keydown", (e) => {{
                if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
                if (e.key === "h" || e.key === "H" || e.key === "c" || e.key === "C") {{
                    e.preventDefault();
                    toggleHUD();
                }} else if (e.key === "p" || e.key === "P") {{
                    e.preventDefault();
                    togglePin();
                }} else if (e.key === "Escape" && isHudVisible) {{
                    hideHUD(true);
                }}
            }});

            // Start initial timer
            resetAutoHideTimer();
        }}

        function toggleTour() {{
            isTouring = !isTouring;
            const btn = document.getElementById("tour-btn");
            if (isTouring) {{
                btn.classList.add("active");
                btn.textContent = "Pause Orbit";
                tourAngle = Math.atan2(camera.position.z - controls.target.z, camera.position.x - controls.target.x);
                if (!isPinned) {{
                    setTimeout(() => hideHUD(), 400);
                }}
            }} else {{
                btn.classList.remove("active");
                btn.textContent = "Tour Orbit";
            }}
        }}

        function toggleWireframe() {{
            wireframeMesh.visible = !wireframeMesh.visible;
            document.getElementById("wire-btn").classList.toggle("active", wireframeMesh.visible);
        }}

        function onMouseMove(event) {{
            if (isInteractingCanvas) {{
                const probeCard = document.getElementById("probe-card");
                if (probeCard) probeCard.style.display = "none";
                return;
            }}

            mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
            mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

            raycaster.setFromCamera(mouse, camera);
            const intersects = raycaster.intersectObject(terrainMesh);
            const probeCard = document.getElementById("probe-card");

            if (intersects.length > 0) {{
                const pt = intersects[0].point;
                const u = pt.x / WORLD_W + 0.5;
                const v = pt.z / WORLD_H + 0.5;
                if (u >= 0 && u <= 1 && v >= 0 && v <= 1) {{
                    const elev = sampleGrid(v * (ROWS - 1), u * (COLS - 1));
                    const lat = B.lat_max - v * (B.lat_max - B.lat_min);
                    const lon = B.lon_min + u * (B.lon_max - B.lon_min);

                    // nearest settlement, distance + compass direction from it
                    let best = null, bestD = Infinity;
                    const kx = SIZE_KM[0] / (B.lon_max - B.lon_min), ky = SIZE_KM[1] / (B.lat_max - B.lat_min);
                    for (const f of TERRAIN_DATA.features) {{
                        if (f.category !== "settlement") continue;
                        const dx = (lon - f.lon) * kx, dy = (lat - f.lat) * ky;
                        const d = dx * dx + dy * dy;
                        if (d < bestD) {{ bestD = d; best = {{ f, dx, dy }}; }}
                    }}
                    let near = "";
                    if (best) {{
                        const mi = Math.sqrt(bestD) * 0.621371;
                        const dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
                        const dir = dirs[Math.round(((Math.atan2(best.dx, best.dy) * 180 / Math.PI) + 360) % 360 / 45) % 8];
                        near = mi < 0.25 ? "In " + best.f.name : mi.toFixed(1) + " mi " + dir + " of " + best.f.name;
                    }}

                    probeCard.style.display = "block";
                    probeCard.style.opacity = "1";
                    document.getElementById("probe-val").textContent = elev.toFixed(0) + " ft (" + (elev * 0.3048).toFixed(0) + " m)";
                    document.getElementById("probe-sub").textContent = "Lat: " + lat.toFixed(4) + "° N | Lon: " + Math.abs(lon).toFixed(4) + "° W";
                    document.getElementById("probe-near").textContent = near;

                    if (probeTimer) clearTimeout(probeTimer);
                    probeTimer = setTimeout(() => {{
                        probeCard.style.opacity = "0";
                        setTimeout(() => {{
                            if (probeCard.style.opacity === "0") probeCard.style.display = "none";
                        }}, 250);
                    }}, 2500);
                    return;
                }}
            }}
            probeCard.style.display = "none";
        }}

        function onWindowResize() {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
            updatePOIScreens();
        }}

        function animate() {{
            requestAnimationFrame(animate);

            if (isCamTransitioning) {{
                camTransitionProgress += 0.035;
                if (camTransitionProgress >= 1.0) {{
                    camTransitionProgress = 1.0;
                    isCamTransitioning = false;
                }}
                const t = 1 - Math.pow(1 - camTransitionProgress, 3);
                camera.position.lerpVectors(camStartPos, camEndPos, t);
                controls.target.lerpVectors(targetStartPos, targetEndPos, t);
                controls.update();
            }} else if (isTouring) {{
                tourAngle += 0.0035;
                const orbitR = 78;
                camera.position.x = controls.target.x + Math.cos(tourAngle) * orbitR;
                camera.position.z = controls.target.z + Math.sin(tourAngle) * orbitR;
                camera.position.y = 30 + Math.sin(tourAngle * 2) * 6;
                controls.update();
            }} else {{
                controls.update();
            }}

            updatePOIScreens();
            renderer.render(scene, camera);
        }}

        window.onload = init;
    </script>
</body>
</html>
"""

viewer_path = os.path.join(OUT_DIR, "appalachian_3d_viewer.html")
with open(viewer_path, "w", encoding="utf-8") as f:
    f.write(html_content)

index_path = os.path.join(OUT_DIR, "index.html")
with open(index_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Successfully generated {viewer_path} and {index_path} ({len(html_content)} bytes)")

