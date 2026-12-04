from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import re


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.levels = {}

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        day, level = fields.get("data-date", ""), fields.get("data-level", "")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) and level in "01234" and level:
            self.levels[date.fromisoformat(day)] = int(level)


end = date.today()
try:
    start = end.replace(year=end.year - 1) + timedelta(days=1)
except ValueError:
    start = date(end.year - 1, 3, 1)
request = Request(
    f"https://github.com/users/moon-byme/contributions?from={start}&to={end}",
    headers={"User-Agent": "moon-byme profile calendar"},
)
calendar = Calendar()
with urlopen(request, timeout=30) as response:
    calendar.feed(response.read().decode("utf-8"))

days = (end - start).days + 1
if any(start + timedelta(days=index) not in calendar.levels for index in range(days)):
    raise RuntimeError("GitHub did not return every date in the requested interval")

palette = ("#3d1c2c", "#70203b", "#9e3654", "#ca7085", "#f2c3af")
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 154" role="img">',
    '<title>Atividade no GitHub nos últimos 12 meses</title>',
    '<rect width="960" height="154" rx="5" fill="#24131d"/>',
    '<g fill="#f2c3af" font-family="monospace" font-size="13">',
    '<text x="38" y="24">ATIVIDADE NO GITHUB</text>',
    '<text x="922" y="24" text-anchor="end">ÚLTIMOS 12 MESES</text></g>',
]
for y in range(15, 142, 21):
    for x in (12, 936):
        svg.append(f'<rect x="{x}" y="{y}" width="12" height="7" rx="2" fill="#edb29c"/>')
for index in range(days):
    day = start + timedelta(days=index)
    column, row = divmod(index + (start.weekday() + 1) % 7, 7)
    x, y = 40 + column * 16.6, 38 + row * 15
    color = palette[calendar.levels[day]]
    svg.append(f'<rect x="{x:.1f}" y="{y}" width="13" height="12" rx="2" fill="{color}"/>')
svg.append("</svg>")
target = Path("assets/contributions.svg")
target.parent.mkdir(exist_ok=True)
target.write_text("\n".join(svg) + "\n", encoding="utf-8")
