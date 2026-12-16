import { useEditorState, type Editor } from '@tiptap/react'

export default function Toolbar({ editor }: { editor: Editor }) {
  const state = useEditorState({
    editor,
    selector: ({ editor: e }) => ({
      bold: e.isActive('bold'),
      italic: e.isActive('italic'),
      underline: e.isActive('underline'),
      h1: e.isActive('heading', { level: 1 }),
      h2: e.isActive('heading', { level: 2 }),
      h3: e.isActive('heading', { level: 3 }),
      bullet: e.isActive('bulletList'),
      ordered: e.isActive('orderedList'),
    }),
  })
  const chain = () => editor.chain().focus()

  const buttons: { label: string; title: string; active: boolean; run: () => void; className?: string }[] = [
    { label: 'B', title: 'Bold (Ctrl+B)', active: state.bold, run: () => chain().toggleBold().run(), className: 'b' },
    { label: 'I', title: 'Italic (Ctrl+I)', active: state.italic, run: () => chain().toggleItalic().run(), className: 'i' },
    { label: 'U', title: 'Underline (Ctrl+U)', active: state.underline, run: () => chain().toggleUnderline().run(), className: 'u' },
    { label: 'H1', title: 'Heading 1', active: state.h1, run: () => chain().toggleHeading({ level: 1 }).run() },
    { label: 'H2', title: 'Heading 2', active: state.h2, run: () => chain().toggleHeading({ level: 2 }).run() },
    { label: 'H3', title: 'Heading 3', active: state.h3, run: () => chain().toggleHeading({ level: 3 }).run() },
    { label: '• List', title: 'Bulleted list', active: state.bullet, run: () => chain().toggleBulletList().run() },
    { label: '1. List', title: 'Numbered list', active: state.ordered, run: () => chain().toggleOrderedList().run() },
  ]

  return (
    <div className="toolbar" role="toolbar" aria-label="Formatting">
      {buttons.map(b => (
        <button key={b.label} type="button" title={b.title} aria-pressed={b.active}
          className={`${b.className ?? ''} ${b.active ? 'active' : ''}`} onClick={b.run}>
          {b.label}
        </button>
      ))}
    </div>
  )
}
