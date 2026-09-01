export default function DevShowcase() {
  return (
    <div className="p-8 space-y-12 max-w-5xl mx-auto">
      <h1 className="text-4xl font-semibold mb-8">Design System Showcase</h1>

      <section>
        <h2 className="text-2xl mb-4">Brand Colors</h2>
        <div className="flex gap-4">
          <div className="w-24 h-24 bg-primary rounded-md shadow-sm flex items-center justify-center text-white">primary</div>
          <div className="w-24 h-24 bg-primary-hover rounded-md shadow-sm flex items-center justify-center text-white text-sm text-center">primary hover</div>
          <div className="w-24 h-24 bg-ink rounded-md shadow-sm flex items-center justify-center text-white">ink</div>
          <div className="w-24 h-24 bg-ink-soft rounded-md shadow-sm flex items-center justify-center text-white">ink soft</div>
          <div className="w-24 h-24 bg-accent rounded-md shadow-sm flex items-center justify-center text-white">accent</div>
        </div>
      </section>

      <section>
        <h2 className="text-2xl mb-4">Semantic Colors</h2>
        <div className="flex gap-4">
          <div className="w-24 h-24 bg-allow rounded-md shadow-sm flex items-center justify-center text-white">allow</div>
          <div className="w-24 h-24 bg-block rounded-md shadow-sm flex items-center justify-center text-white">block</div>
          <div className="w-24 h-24 bg-escalate rounded-md shadow-sm flex items-center justify-center text-white">escalate</div>
        </div>
      </section>

      <section>
        <h2 className="text-2xl mb-4">Shadows</h2>
        <div className="flex gap-8 p-8 bg-surface-raised border border-border rounded-lg">
          <div className="w-32 h-32 bg-surface rounded-md shadow-low flex items-center justify-center">low</div>
          <div className="w-32 h-32 bg-surface rounded-md shadow-medium flex items-center justify-center">medium</div>
          <div className="w-32 h-32 bg-surface rounded-md shadow-high flex items-center justify-center">high</div>
        </div>
      </section>

      <section>
        <h2 className="text-2xl mb-4">Typography</h2>
        <div className="space-y-4">
          <h1 className="text-4xl">Heading 1 Display</h1>
          <h2 className="text-3xl">Heading 2 Display</h2>
          <p className="text-base text-text-muted">Body text in Inter. This is muted text.</p>
          <p className="font-mono text-sm text-ink bg-gray-100 p-2 rounded">font-mono: JSON logs will look like this</p>
        </div>
      </section>
    </div>
  )
}
