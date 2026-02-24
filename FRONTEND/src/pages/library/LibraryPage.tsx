import PageHeader from '@/components/common/PageHeader';
import { Search, Plus } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useState } from 'react';

// Stub for books since no backend model exists yet
const fallbackBooks = [
  { id: '1', title: 'Calculus Early Transcendentals', author: 'James Stewart', isbn: '978-1305272378', category: 'Mathematics', total: 10, available: 4 },
  { id: '2', title: 'University Physics', author: 'Young & Freedman', isbn: '978-0135216118', category: 'Physics', total: 8, available: 0 },
];

export default function LibraryPage() {
  const [search, setSearch] = useState('');
  const filtered = fallbackBooks.filter(b => b.title.toLowerCase().includes(search.toLowerCase()) || b.author.toLowerCase().includes(search.toLowerCase()));

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="Library"
        description="Manage books, issues, and returns"
        action={
          <button className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
            <Plus className="w-4 h-4" />
            Add Book
          </button>
        }
      />

      <div className="relative max-w-sm">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search books..."
          className="w-full h-10 pl-10 pr-4 rounded-lg bg-card border border-border text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/30"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map(book => (
          <div key={book.id} className="bg-card border border-border rounded-xl p-5 hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start mb-2">
              <h3 className="text-sm font-semibold text-foreground leading-tight">{book.title}</h3>
              <span className={cn(
                'inline-flex px-2 py-0.5 rounded-full text-xs font-medium shrink-0 ml-2',
                book.available > 0 ? 'bg-success/10 text-success' : 'bg-destructive/10 text-destructive'
              )}>
                {book.available > 0 ? 'Available' : 'Issued'}
              </span>
            </div>
            <p className="text-xs text-muted-foreground mb-3">{book.author}</p>
            <div className="flex gap-4 text-xs text-muted-foreground">
              <span>ISBN: {book.isbn}</span>
              <span>{book.available}/{book.total} copies</span>
            </div>
            <span className="inline-flex mt-3 px-2 py-0.5 rounded bg-secondary text-xs text-muted-foreground">{book.category}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
