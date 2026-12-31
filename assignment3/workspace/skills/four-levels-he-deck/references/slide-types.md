# סוגי השקופיות

קובץ JSON אחד לכל שקופית. אין להוסיף שדות שלא מופיעים כאן.
הדוגמאות מראות את המבנה בלבד, עם סיפור אחר. התוכן, השמות והקוד מגיעים מה-brief, מהמקורות ומ-`/examples`.
שדות בכל שקופית: `id`, `type`, `title`, `notes`, `sources`. בכל שקופית חוץ מ-`title` יש גם
`explanation`, ובשקופית ששייכת לרמה אחת גם `level`.
ערכי `level`: ‏`building_blocks`, `orchestration`, `agent`, `agent_harness`.

## title

```json
{"id": "opening", "type": "title", "title": "ארבע רמות של LangChain", "subtitle": "אותו בודק משלוחים, בארבע דרכי בנייה", "notes": "נכיר ארבע דרכים לבנות את אותו בודק משלוחים, ונראה בכל שלב מה הספרייה עושה ומה נשאר לנו.", "sources": ["lab1"]}
```

## explanation: שתיים עד ארבע נקודות

```json
{"id": "orchestration-mechanism", "type": "explanation", "level": "orchestration", "title": "איך בנוי גרף ב-LangGraph", "explanation": "המפתח קובע את הצעדים ואת המעברים ביניהם.", "points": [{"heading": "State", "text": "מילון משותף שכל צומת קורא. כאן הוא מחזיק את `order_id` ו-`status`."}, {"heading": "Nodes", "text": "פונקציות Python רגילות. כל אחת מחזירה רק את השדות שהיא מעדכנת."}, {"heading": "Edges", "text": "קשתות קובעות מה רץ אחר כך. קשת מותנית בוחרת לפי תוכן ה-State."}], "notes": "גרף הוא קבוצה של פונקציות שמחוברות בסדר שקבענו מראש. הצומת הראשון מחפש הזמנה, והקשת המותנית בודקת אם היא נמצאה. שימו לב שאין כאן קריאה למודל, ולכן קל לבדוק את התוצאה.", "sources": ["lab2", "langgraph-graph-api"]}
```

## code: דוגמה עם קלט, תוצאה ומגבלה

- `code_origin`: ‏`source` להעתקה מהמקור, `adapted` להתאמה שלנו, `new` לדוגמה חדשה.
- `output_was_measured`: ‏`true` רק אם `/examples/README.md` כותב Measured.
- `depends_on`: שמות שמוגדרים בקוד קודם. אם אין כאלה, להשמיט את השדה.

```json
{"id": "agent-example", "type": "code", "level": "agent", "title": "בדיקת משלוח עם `create_agent`", "explanation": "הלולאה שכתבנו ידנית מגיעה מוכנה.", "code": "from langchain.agents import create_agent\n\nagent = create_agent(model=llm, tools=[find_order])\nresult = agent.invoke(\n    {\"messages\": [{\"role\": \"user\", \"content\": question}]}\n)\nprint(result[\"messages\"][-1].content)", "code_origin": "adapted", "depends_on": "llm, find_order, question", "input": "איפה הזמנה A17?", "expected_output": "תשובה שמזכירה את `shipped`.", "output_was_measured": false, "limitation": "הסוכן עלול לענות בלי לקרוא לכלי.", "notes": "הסוכן מקבל מודל וכלי, ומריץ בעצמו את הלולאה שכתבנו ברמה הראשונה. התוצאה היא רשימת כל ההודעות, ולכן קוראים את האחרונה. עדיין צריך לבדוק שהתשובה תואמת את נתוני ההזמנה.", "sources": ["lab3", "langchain-agents"]}
```

## comparison: טבלה

שתיים עד ארבע עמודות, שתיים עד חמש שורות. בכל שורה תא אחד לכל עמודה, באותו סדר.

```json
{"id": "comparison", "type": "comparison", "title": "מה מקבלים בכל רמה", "explanation": "כל רמה נשענת על הרמות שלפניה.", "columns": [{"heading": "אבני בניין", "level": "building_blocks"}, {"heading": "תזמור", "level": "orchestration"}, {"heading": "סוכן", "level": "agent"}, {"heading": "מסגרת עבודה לסוכן", "level": "agent_harness"}], "rows": [{"aspect": "מי מריץ את הלולאה", "cells": ["המפתח", "הגרף שהמפתח בנה", "`create_agent`", "`create_deep_agent`"]}, {"aspect": "למה זה מתאים", "cells": ["קריאה בודדת", "תהליך עם צעדים קבועים", "שאלה עם כמה כלים", "משימה ארוכה עם קבצים"]}], "notes": "הטבלה עוזרת לבחור לפי המשימה. מעבר לרמה גבוהה חוסך קוד, אבל אינו מבטיח תשובה טובה יותר. בכל הרמות המפתח אחראי לכלים, להרשאות, לעלות ולבדיקת התוצאה.", "sources": ["lab1", "lab4"]}
```

## diagram: שלושה עד חמישה צעדים

הצעדים מסודרים מימין לשמאל, ולכן לא לכתוב "מלמטה למעלה" או "מלמעלה למטה". `returns` הוא חץ חזרה לצעד קודם, לכל היותר שניים, והספירה מתחילה ב-1.

```json
{"id": "how-it-was-made", "type": "diagram", "title": "איך נוצרה המצגת הזאת", "explanation": "המודל כותב תוכן, וקוד Python מצייר ובודק.", "steps": [{"name": "Brief", "detail": "קהל, מטרות ומקורות מותרים"}, {"name": "Outline", "detail": "הסוכן כותב קובץ לכל שקופית"}, {"name": "Build", "detail": "`build_deck` יוצר PPTX"}, {"name": "Checks", "detail": "בדיקות קבועות על הקובץ"}], "returns": [{"from_step": 4, "to_step": 2, "label": "עד שני סבבי תיקון"}], "notes": "הסוכן קורא את הבקשה ואת הכללים וכותב את התוכן. הציור והבדיקות נעשים בקוד רגיל, ולכן אפשר לבנות את המצגת שוב בלי מודל. אם בדיקה נכשלת, הסוכן מתקן רק את השקופיות שדווחו.", "sources": ["lab4", "python-pptx"]}
```

## sources: רשימת המקורות

הכותרות והקישורים מגיעים מ-`/sources.json`. יש לרשום ב-`sources` כל מזהה שמופיע במצגת.

```json
{"id": "sources", "type": "sources", "title": "מקורות", "explanation": "המעבדות של הקורס והתיעוד הרשמי.", "notes": "אלה המקורות שעליהם נשענת המצגת. קוד המעבדות הוא של Ed Donner ומופץ ברישיון MIT. התיעוד הרשמי מתאר גרסאות חדשות יותר, ולכן ציינו את הגרסאות שבהן השתמשנו בפרויקט.", "sources": ["lab1", "lab2", "lab3", "lab4"]}
```

## כמה טקסט נכנס

מספר התווים הגדול ביותר בכל שדה, כולל רווחים. בקוד: עד 14 שורות, עד 62 תווים בשורה.

| שדה | תווים |
|---|---|
| `title.title` | 30 |
| `title.subtitle` | 100 |
| `*.title` | 48 |
| `*.explanation` | 90 |
| `explanation.heading` | 24 |
| `explanation.text` | 190 |
| `code.depends_on` | 34 |
| `code.input` | 80 |
| `code.expected_output` | 80 |
| `code.limitation` | 80 |
| `comparison.heading` | 17 |
| `comparison.aspect` | 23 |
| `comparison.cells` | 33 |
| `diagram.name` | 14 |
| `diagram.detail` | 45 |
| `diagram.label` | 20 |
