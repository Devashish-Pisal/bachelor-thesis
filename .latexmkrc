# Build with pdfLaTeX. A system-wide rc file (on Debian/Ubuntu: /etc/LatexMk) can
# default to LuaLaTeX, which reflows line breaks and hyphenation across the thesis.
$pdf_mode = 1;
@default_files = ('main.tex');

# Generate the List of Acronyms (glossaries-extra with the `acronym` option).
add_cus_dep('acn', 'acr', 0, 'makeglossaries');
add_cus_dep('glo', 'gls', 0, 'makeglossaries');
$clean_ext .= ' acn acr alg glo gls glg ist';

sub makeglossaries {
    my ($base_name, $path) = fileparse($_[0]);
    my @args = ('-d', $path, $base_name);
    unshift @args, '-q' if $silent;
    return system('makeglossaries', @args);
}
