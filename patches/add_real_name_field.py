#!/usr/bin/env python3
"""
Patches Maigret's index.html template to add a 'Real Name' field that
auto-generates username variants and fills the existing usernames textarea.

Idempotent: re-running on an already-patched file is a no-op.
"""
import sys
from pathlib import Path

MARKER = "<!-- maigret-web: real-name-helper -->"

INJECTION = """            <!-- maigret-web: real-name-helper -->
            <div class="mb-4">
                <label for="real_name" class="form-label h5">🔍 Buscar por nombre real <small class="text-muted">(genera variantes automáticamente)</small></label>
                <input type="text" class="form-control" id="real_name"
                    placeholder="Ej: Juan Martínez Pérez">
                <div class="form-text" id="variants_count">Escribe un nombre completo y se generarán candidatos de username abajo.</div>
            </div>
            <!-- /maigret-web: real-name-helper -->

"""

JS_INJECTION = """
<!-- maigret-web: real-name-helper-js -->
<script>
(function() {
    function generateUsernameVariants(fullName) {
        if (!fullName || !fullName.trim()) return [];

        // Filter out tiny connecting words common in Iberian/Catalan names: i, y, de, del, da, do
        const STOPWORDS = new Set(['i', 'y', 'de', 'del', 'da', 'do', 'la', 'le', 'el', 'van', 'von']);

        const normalized = fullName
            .toLowerCase()
            .normalize('NFD')
            .replace(/[\\u0300-\\u036f]/g, '')
            .replace(/[^a-z\\s]/g, ' ')
            .replace(/\\s+/g, ' ')
            .trim();

        const parts = normalized.split(' ')
            .filter(p => p.length > 0 && !STOPWORDS.has(p));
        if (parts.length === 0) return [];
        if (parts.length === 1) return [parts[0]];

        const first = parts[0];
        const fi = first[0];
        const variants = new Set();
        variants.add(first);

        // For each remaining part, treat it as a candidate "main surname".
        // This handles Spanish 'Juan Martinez Perez' (Martinez is the primary
        // surname in handles, Perez is also worth trying), plus middle-name cases.
        const surnameCandidates = parts.slice(1);
        for (const sn of surnameCandidates) {
            const si = sn[0];
            variants.add(first + sn);          // juanmartinez
            variants.add(first + '.' + sn);    // juan.martinez
            variants.add(first + '_' + sn);    // juan_martinez
            variants.add(first + '-' + sn);    // juan-martinez
            variants.add(fi + sn);             // jmartinez
            variants.add(first + si);          // juanm
            variants.add(sn + first);          // martinezjuan
            variants.add(sn + '.' + first);    // martinez.juan
        }

        // For 3-part names, also include the full concatenation
        if (parts.length === 3) {
            const [a, b, c] = parts;
            variants.add(a + b + c);
            variants.add(a[0] + b[0] + c);
            variants.add(a + b[0] + c);
        }

        return [...variants];
    }

    document.addEventListener('DOMContentLoaded', function() {
        const nameInput = document.getElementById('real_name');
        const usernamesField = document.getElementById('usernames');
        const counter = document.getElementById('variants_count');
        if (!nameInput || !usernamesField) return;

        let timer;
        nameInput.addEventListener('input', function() {
            clearTimeout(timer);
            timer = setTimeout(() => {
                const variants = generateUsernameVariants(this.value);
                usernamesField.value = variants.join(' ');
                if (counter) {
                    counter.textContent = variants.length
                        ? `${variants.length} variantes generadas. Puedes editarlas abajo antes de buscar.`
                        : 'Escribe un nombre completo y se generarán candidatos de username abajo.';
                }
            }, 250);
        });
    });
})();
</script>
<!-- /maigret-web: real-name-helper-js -->
"""

def patch_template(path: Path) -> bool:
    if not path.exists():
        print(f"ERROR: template not found at {path}", file=sys.stderr)
        return False

    content = path.read_text(encoding='utf-8')

    if MARKER in content:
        print(f"Already patched: {path}")
        return True

    # Find the anchor: the <textarea id="usernames" ...> line.
    # We inject our HTML right BEFORE its enclosing <div class="mb-4"> wrapper.
    anchor = '<label for="usernames" class="form-label h5">'
    idx = content.find(anchor)
    if idx == -1:
        print(f"ERROR: anchor '{anchor}' not found in {path}", file=sys.stderr)
        return False

    # Walk back to the start of the <div class="mb-4"> that wraps the username textarea
    div_start = content.rfind('<div class="mb-4">', 0, idx)
    if div_start == -1:
        print(f"ERROR: enclosing <div> not found", file=sys.stderr)
        return False

    new_content = content[:div_start] + INJECTION + content[div_start:]

    # Append JS at end of file (after {% endblock %} if present, otherwise EOF)
    if '{% endblock %}' in new_content:
        new_content = new_content.replace('{% endblock %}', JS_INJECTION + '{% endblock %}', 1)
    else:
        new_content = new_content + JS_INJECTION

    path.write_text(new_content, encoding='utf-8')
    print(f"Patched: {path}")
    return True


def main():
    # Find Maigret's installed template
    try:
        import maigret
        pkg_dir = Path(maigret.__file__).parent
    except ImportError:
        print("ERROR: maigret not installed", file=sys.stderr)
        sys.exit(1)

    template_path = pkg_dir / 'web' / 'templates' / 'index.html'
    if not patch_template(template_path):
        sys.exit(1)


if __name__ == '__main__':
    main()
