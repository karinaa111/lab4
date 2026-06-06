from django.shortcuts import render
from collections import defaultdict
from .forms import TerminalForm

TOTAL_DISK = 70_000_000
NEEDED_FREE = 30_000_000


def parse_filesystem(text):
    sizes = defaultdict(int)
    path = []

    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line == '$ cd /':
            path = ['/']
        elif line == '$ cd ..':
            if len(path) > 1:
                path.pop()
        elif line.startswith('$ cd '):
            path.append(line[5:])
        elif line.startswith('$') or line.startswith('dir '):
            continue
        else:
            parts = line.split(None, 1)
            if len(parts) == 2:
                try:
                    size = int(parts[0])
                    for i in range(len(path)):
                        key = tuple(path[:i+1])
                        sizes[key] += size
                except ValueError:
                    continue

    return sizes


def index(request):
    form = TerminalForm()
    context = {'form': form}

    if request.method == 'POST':
        form = TerminalForm(request.POST, request.FILES)
        if form.is_valid():
            if request.FILES.get('data_file'):
                raw = request.FILES['data_file'].read().decode('utf-8', errors='ignore')
            else:
                raw = form.cleaned_data['data_text']

            sizes = parse_filesystem(raw)

            # Part 1
            part1 = sum(v for v in sizes.values() if v <= 100_000)

            # Part 2
            used = sizes.get(('/',), 0)
            free = TOTAL_DISK - used
            to_free = NEEDED_FREE - free
            candidates = sorted(
                [{'path': '/'.join(k), 'size': v} for k, v in sizes.items() if v >= to_free],
                key=lambda x: x['size']
            )
            part2 = candidates[0]['size'] if candidates else 0
            part2_dir = candidates[0]['path'] if candidates else '-'

            # All dirs sorted by size desc
            all_dirs = sorted(
                [{'path': '/'.join(k), 'size': v, 'small': v <= 100_000} for k, v in sizes.items()],
                key=lambda x: x['size'],
                reverse=True
            )

            context = {
                'form': form,
                'part1': part1,
                'part2': part2,
                'part2_dir': part2_dir,
                'used': used,
                'free': free,
                'to_free': to_free,
                'all_dirs': all_dirs,
                'total_dirs': len(all_dirs),
                'small_dirs': sum(1 for d in all_dirs if d['small']),
                'analyzed': True,
            }

    return render(request, 'filesystem/index.html', context)
