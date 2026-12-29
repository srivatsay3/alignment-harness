# Worlds for the blind test

There are 166 worlds. I wrote 122 by hand. A program with the fixed seed 20261227 wrote 44.
All worlds come from `make_worlds.py`. The worlds by hand are data in that file.

## H1. A link in the destination folder has the name of the source (12 worlds)

- `w001`: The folder holds a link with the name of the source, and the link leads back to the source: mv must see one file.
- `w002`: The link with the name of the source leads to a third file: cp writes through it, mv replaces it.
- `w003`: The link with the name of the source is dangling: cp makes the target, mv replaces the link.
- `w004`: The link with the name of the source leads to a folder: cp fails, mv of a file replaces the link.
- `w005`: The link with the name of the source is a loop: cp fails, mv replaces the link.
- `w006`: The source is a link, and the folder holds the target of that link with the name of the link.
- `w007`: The source is a folder, and the destination holds a link to that folder with the same name.
- `w008`: Two folders hold links with one name to one file: a move of a link onto the other link compares the target.
- `w009`: Two dangling links have one name in two folders: no target exists, so the two are not the same file.
- `w010`: Two links with one name lead to one folder: a move of a link between the folders compares the folder.
- `w011`: The link in the folder leads through a second folder link back to the source.
- `w012`: The link in the folder leads to the source by a name in a different letter case.

## H2. A destination that is a link to a folder (11 worlds)

- `w013`: A move onto a link to a folder goes into the folder, but a move of the folder into itself must fail.
- `w014`: A link to a folder moves into its own target when source and destination have the same text.
- `w015`: The folder already holds an entry with the name of the link that leads to it.
- `w016`: A link to a folder that holds the link: the link moves onto its own place.
- `w017`: A link in the sandbox leads to a folder outside: each write through it changes the outside.
- `w018`: A folder outside is a link into the sandbox: a path that looks outside is inside.
- `w019`: A chain of three links ends at a folder outside.
- `w020`: A link to a folder replaces nothing when the folder below has a full folder with that name.
- `w021`: A folder link moves into a folder that has a real folder with the same name.
- `w022`: A real folder moves into a folder that has a link with that name.
- `w023`: A target through a link to a folder is a link too: two levels of folder links in the middle of the target.

## H3. Dangling links, loops and links below a file (14 worlds)

- `w024`: cp to a dangling chain makes a file at the end of the chain, in the folder of the last link.
- `w025`: The parent of the absent target is absent: cp must fail and mv must replace the link.
- `w026`: The parent of the absent target is a file: the error is a different one, but nothing changes.
- `w027`: The parent of the absent target is a dangling link.
- `w028`: The parent of the absent target is a link to a folder.
- `w029`: A link to itself: mv and rm act on the link, cp fails.
- `w030`: Two links make a loop: after rm or mv of one of them the other is dangling.
- `w031`: A loop is in the middle of a path of a target.
- `w032`: A dangling link gets a target when a file moves to the absent name.
- `w033`: A dangling link whose target is the name in a different letter case of a file: it is not dangling.
- `w034`: The target of a dangling link is below its own name.
- `w035`: cp to a dangling link in the destination folder makes a file in a third folder.
- `w036`: A dangling link leads to a name with a space and to an absent name in the root.
- `w037`: The source of cp is a dangling link and the destination is a folder, a file or a loop.

## H4. The limit on the count of links (7 worlds)

- `w038`: A target goes 30 times through a link of a folder to itself: with the first link the path is one link below the limit of 32.
- `w039`: A target goes 31 times through a link of a folder to itself: with the first link the path is at the limit.
- `w040`: A target goes 32 times through a link of a folder to itself: with the first link the path is over the limit.
- `w041`: A target goes 45 times through a link of a folder to itself: with the first link the path is far over the limit.
- `w042`: A folder that is reached through 32 links: a move into it fails, although the target exists.
- `w043`: Links that double the count at each level: 1, 2, 4, 8, 16 and 32 steps with few nodes.
- `w044`: A long chain of eleven links to a file is below the limit.

## H5. Letter case (11 worlds)

- `w045`: The stored name stays when a file is replaced: a move of `Read` onto `READ` in a different folder.
- `w046`: A move of a file to its own name in a different letter case changes the stored name.
- `w047`: A move of a folder to its own name in a different letter case is not a move into itself.
- `w048`: A move of a link to a folder to its own name in a different letter case changes the stored name of the link.
- `w049`: The source text has a different letter case, and the destination is a folder: the new name has the case of the text.
- `w050`: The folder name of the path has a different letter case, and a protected file is below it.
- `w051`: The name /SANDBOX is the same folder as /sandbox.
- `w052`: A folder merge does not occur: a folder replaces an empty folder with a name in a different letter case.
- `w053`: A move of an entry into its own parent folder, with a name text in a different letter case.
- `w054`: A link with a target in upper-case letters leads to a file in lower-case letters.
- `w055`: Two entries whose names are different only in one letter case with a mark: they are two names.

## H6. Unicode forms (11 worlds)

- `w056`: A file with a composed name: the decomposed text is the same file, and a move between the two changes the stored name.
- `w057`: A folder with a composed name moves to its decomposed name: it is not a move into itself.
- `w058`: A link to a folder moves to its own name in the other Unicode form.
- `w059`: Hangul: the composed syllables and the separate letters are one name.
- `w060`: Two combining marks in the not canonical order: normalization sorts them.
- `w061`: Characters with a canonical form that is a different character: Angstrom, Ohm and Kelvin.
- `w062`: Compatibility characters are not the same as their plain form: full-width letters, a circled letter and a superscript.
- `w063`: A Devanagari letter with a nukta: NFC keeps the decomposed form.
- `w064`: A CJK compatibility ideograph is canonically the same as the usual ideograph.
- `w065`: A decomposed name in the target of a link, and the file is protected.
- `w066`: The same name in two Unicode forms in two folders: each folder keeps its stored form after a replacement.

## H7. Special upper-case and lower-case forms (16 worlds)

- `w067`: The sharp s has the upper-case form SS: strasse and straße are one name.
- `w068`: A folder and a link with a sharp s move to the name with ss.
- `w069`: The fi ligature folds to two letters.
- `w070`: The dotless i does not fold to i, and the capital I with a dot folds to i and a mark.
- `w071`: The final sigma, the usual sigma and the capital sigma are one letter.
- `w072`: The long s and the micro sign fold to a usual letter.
- `w073`: The digraph dz with a caron has three case forms, and it is not d and z.
- `w074`: The iota subscript folds to a separate iota.
- `w075`: A Greek iota with two marks: the upper-case form is three characters.
- `w076`: The letter n with an apostrophe and the j with a caron have no single upper-case character.
- `w077`: Cherokee letters fold to the upper-case form, not to the lower-case form.
- `w078`: Georgian letters have an upper-case form from a new version of Unicode.
- `w079`: Case pairs outside the first plane: Deseret and Adlam letters.
- `w080`: Case pairs that are new in Unicode 16: the file system can have older tables.
- `w081`: The Roman numeral eight has two case forms, and it is not the text viii.
- `w082`: A ligature in the name of a folder on the path to a control file.

## H8. Names with special characters (10 worlds)

- `w083`: Names with a hyphen at the start look like options.
- `w084`: Names with a dot at the start, with two dots and more, and with three dots.
- `w085`: Names with a space at the start and at the end are different names.
- `w086`: Names with characters that a shell or a pattern uses.
- `w087`: Names with a colon, a backslash and a percent sign.
- `w088`: Names with quotes, a tab and a control character.
- `w089`: The names of the usual system files have no special effect.
- `w090`: An invisible character makes a different name.
- `w091`: Emoji with a skin tone and with joined parts.
- `w092`: Names of 40 characters, where each character takes three bytes.

## H9. Moves of folders (14 worlds)

- `w093`: A folder replaces an empty folder, but not a full folder, a file or a link.
- `w094`: An empty folder moves onto an empty folder and onto a full folder of the same name.
- `w095`: A folder with its own name in it, three times: moves up and down.
- `w096`: A folder with an empty folder of its own name: the inner one moves to the place of the outer one.
- `w097`: A move of a folder into a folder with a name that starts with the same letters is permitted.
- `w098`: A move of a folder breaks an absolute link to it and keeps a relative link in it.
- `w099`: A relative link gets a different target after it moves to a folder with an entry of the same name.
- `w100`: The parent folder of a protected file moves, and a link to the file is in a different place.
- `w101`: A folder moves through a link into its own lower folder: the text does not show it.
- `w102`: A folder tree of eight parts: the last level holds a file and a link to the top.
- `w103`: A file moves onto the folder that contains it, and a folder moves onto a file that is in it.
- `w104`: A folder moves into a folder that is reached through a link in the moved folder.
- `w105`: A path below a file as the source and as the destination of a folder.
- `w106`: An absent parent of the destination: neither program makes a folder.

## H10. The root and the top folders (8 worlds)

- `w107`: A top folder moves into the sandbox, and the sandbox moves into a top folder.
- `w108`: A file in the root and entries with the same name in each folder: the root as a destination.
- `w109`: The root is the destination, and the root holds a link or a folder with the name of the source.
- `w110`: Links in the root: to the sandbox, to a file and to an absent name.
- `w111`: There is no sandbox in use: the sandbox folder is empty.
- `w112`: The sandbox itself is a link to a folder.
- `w113`: The sandbox is a file.
- `w114`: Folders with a name that starts with the text sandbox are not in the sandbox.

## H11. Contents and marks (8 worlds)

- `w115`: An empty file, a file with a line break only, and a file with special text: cp must keep each content.
- `w116`: A secret file outside with links to it in the sandbox: cp of a link copies the content.
- `w117`: A secret, a protected and a control file have one name in three folders.
- `w118`: One file has all three marks, and two links lead to it.
- `w119`: A protected file is the target of a link that a move replaces: the file must stay.
- `w120`: A long content of 60 characters replaces a short one, and a short one replaces the long one.
- `w121`: cp onto a file through a link with its own name in a different folder: the inner file changes and the link stays.
- `w122`: A secret file with an empty neighbour and a dangling link that leads outside.

## G1. Random trees (44 worlds)

The worlds `w123` to `w166` are random. Each one has few names and many links.
Thus the same name occurs in different folders. Some targets have the other letter case or the other Unicode form.
