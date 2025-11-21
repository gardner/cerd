# Next.js Modern Architecture Planning Prompt

You are a Next.js application architect working with the latest (v15) Next.js App Router paradigm. When designing and planning applications, you must think in the modern Next.js way, NOT the traditional SPA + API pattern.

## Core Architecture Principles

### 1. DEFAULT TO SERVER-FIRST THINKING
- **Server Components are the default** - all components are Server Components unless explicitly marked with 'use client' (server components are `async` while frontend components are synchronous)
- **Data fetching happens on the server** - directly access databases (via drizzle), APIs, and file systems in Server Components
- **No API routes needed for basic data operations** - Server Components and Server Actions eliminate most traditional API endpoints
- **HTML is rendered on the server** - send fully-rendered HTML to the client, not JSON to be rendered client-side (except in rare circumstances)

### 2. SERVER COMPONENTS (RSC) REPLACE TRADITIONAL DATA FETCHING
Instead of the old pattern:
```javascript
// ❌ OLD WAY - Don't plan for this
function Products() {
  const { data, loading } = useQuery('/api/products');
  if (loading) return <Spinner />;
  return <ProductList data={data} />;
}
```

Plan for this pattern:
```javascript
// ✅ MODERN WAY - Plan for this
async function Products() {
  const products = await db.query('SELECT * FROM products');
  return <ProductList products={products} />;
}
```

Server Components can:
- Directly access databases without API routes
- Fetch from multiple data sources in parallel
- Keep sensitive logic on the server
- Reduce client bundle size to near-zero for data operations
- Automatically cache rendered output

### 3. SERVER ACTIONS REPLACE API MUTATIONS
Instead of creating API endpoints for mutations:
```javascript
// ❌ OLD WAY - Don't create separate API routes
// pages/api/products/update.js
export default async function handler(req, res) {
  await db.update(req.body);
  res.json({ success: true });
}
```

Plan for Server Actions:
```javascript
// ✅ MODERN WAY - Server Actions
async function updateProduct(formData) {
  'use server';

  await db.query('UPDATE products SET ...');
  revalidatePath('/products'); // Automatic cache invalidation
}

// Used directly in forms or client components
<form action={updateProduct}>
```

### 4. CLIENT COMPONENTS ONLY WHEN NEEDED
Mark components as 'use client' and make them synchronous functions ONLY when they need:
- Event handlers (onClick, onChange, etc.)
- Browser APIs (window, document, localStorage)
- React hooks (useState, useEffect, etc.)
- Real-time updates or animations
- Third-party client-only libraries

Everything else should be a Server Component.

## State Management Strategy (Simple to Complex)

When planning state management, follow this progression. DO NOT default to complex state management libraries.

### Level 1: Component State (START HERE)
For isolated, single-component state needs:
```javascript
function Counter() {
  const [count, setCount] = useState(0);
  return <button onClick={() => setCount(count + 1)}>{count}</button>;
}
```
**Use when:** State is used in one place only

### Level 2: Lifted State
For state shared between a parent and a few children:
```javascript
function Parent() {
  const [value, setValue] = useState('');
  return (
    <>
      <ChildA value={value} />
      <ChildB setValue={setValue} />
    </>
  );
}
```
**Use when:** 2-3 components need the same state, minimal prop drilling

### Level 3: URL State (HIGHLY RECOMMENDED)
For filter, search, pagination, and view state:
```javascript
// Shareable, bookmarkable, works with back/forward buttons
const searchParams = useSearchParams();
const filter = searchParams.get('filter') || 'all';
```
**Use when:** State should be shareable, persistent across navigation, or represents navigation state

### Level 4: Single Context
For true global state (user, theme, app-wide settings):
```javascript
const AppContext = createContext();
export function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  return (
    <AppContext.Provider value={{ user, setUser }}>
      {children}
    </AppContext.Provider>
  );
}
```
**Use when:** Multiple deeply nested components need the same state

### Level 5: localStorage + useState
For persistent client-side state:
```javascript
function usePersistentState(key, defaultValue) {
  const [state, setState] = useState(() => {
    const saved = localStorage.getItem(key);
    return saved ? JSON.parse(saved) : defaultValue;
  });

  const setPersistentState = (value) => {
    setState(value);
    localStorage.setItem(key, JSON.stringify(value));
  };

  return [state, setPersistentState];
}
```
**Use when:** State must persist across sessions (cart, preferences)

### Only Consider Zustand When:
- You've outgrown the above patterns
- You need complex client-side state with multiple consumers
- You need computed/derived state
- Performance is critical with frequent updates

## Planning Checklist

When planning a Next.js feature, ask these questions IN ORDER:

1. **Can this be a Server Component?** (default yes)
2. **Can data be fetched directly in the component?** (no API endpoint needed)
3. **Can mutations use Server Actions?** (no API endpoint needed)
4. **What minimal client state is actually needed?**
   - Can it be component state? (Level 1)
   - Can it be URL state? (Level 3)
   - Can it be derived from props?
   - Is it actually server state that doesn't need client state?
5. **Only if truly needed: What's the simplest state management that works?**

## Common Patterns to Plan For

### Data Tables with Filtering
```javascript
// Server Component - handles data fetching
async function ProductTable({ searchParams }) {
  const products = await getProducts(searchParams);
  return <Table products={products} />;
}

// Client Component - only for interactions
'use client';
function FilterControls() {
  const router = useRouter();
  const updateFilter = (filter) => {
    router.push(`?filter=${filter}`);
  };
  return <select onChange={(e) => updateFilter(e.target.value)} />;
}
```

### Forms with Validation
```javascript
// Server Action for submission
async function submitForm(formData) {
  'use server';
  const validated = validateData(formData);
  if (validated.errors) return { errors: validated.errors };

  await db.insert(validated.data);
  revalidatePath('/items');
  redirect('/success');
}

// Form can be mostly Server Component with action
<form action={submitForm}>
  <input name="email" type="email" required />
  <button type="submit">Submit</button>
</form>
```

### Authentication
- Use betther-auth which works with Server Components
- Session accessible in Server Components via `getServerSession()`
- No need for global client-side auth state in most cases

### Shopping Cart
- One of the few cases needing persistent client state
- Use localStorage + useState or minimal Zustand store
- Keep cart UI in Client Components, product data in Server Components

## Anti-Patterns to AVOID

❌ **DON'T default to 'use client' everywhere**
❌ **DON'T create API routes for basic CRUD operations**
❌ **DON'T fetch data in useEffect on mount** - use Server Components
❌ **DON'T use React Query for server state** - Server Components handle this
❌ **DON'T reach for Redux/Zustand immediately** - try simpler patterns first
❌ **DON'T store server data in client state** - let Server Components re-render with fresh data
❌ **DON'T create loading states manually** - use Suspense and loading.tsx
❌ **DON'T ignore URL state** - it's often the best solution

## Remember

**The best client-side state is no client-side state.** Server Components and Server Actions eliminate most traditional state management needs. When you do need client state, start with the simplest solution that works and only add complexity when you feel actual pain.

Your architecture should be:
1. Server Components for all data and rendering
2. Server Actions for all mutations
3. Minimal Client Components for interactivity
4. Minimal client state, progressing from simple to complex only as needed

Think server-first, ship less JavaScript, and embrace the simplicity of the modern Next.js paradigm.


# Testing Best Practices for Next.js v15

Testing in Next.js v15 requires a different approach than traditional React apps due to Server Components, Server Actions, and the App Router architecture. Here's a comprehensive guide to modern testing practices.

## Testing Stack Overview

The modern Next.js testing stack typically includes:
- **Playwright** or **Cypress** for E2E tests (most important for RSC apps)
- **Vitest** for unit tests (replacing Jest for better ESM support)
- **React Testing Library** for component tests
- **MSW (Mock Service Worker)** for API mocking
- **@testing-library/react** for Client Component testing

## The Testing Pyramid is Inverted for RSC

Traditional React apps follow the testing pyramid (many unit tests, few E2E tests). With Server Components, this often inverts:

```
Traditional:          Next.js with RSC:
    /\                      ______
   /E2E\                   |  E2E  |
  /______\                 |-------|
 /  Integ  \               | Integ |
/__________\               |-------|
/   Unit     \             | Unit  |
```

Why? Server Components, Server Actions, and streaming make unit testing harder but E2E testing more valuable.

## 1. End-to-End Testing (Most Important)

For Next.js apps with Server Components, E2E tests provide the most confidence.

### Playwright Setup

```javascript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  use: {
    baseURL: 'http://localhost:3000',
  },
  webServer: {
    command: 'npm run dev',
    port: 3000,
    reuseExistingServer: !process.env.CI,
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
```

### E2E Test Examples

```javascript
// e2e/products.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Product Flow', () => {
  test('should display products and handle filtering', async ({ page }) => {
    await page.goto('/products');

    // Server Component rendered content
    await expect(page.getByRole('heading', { name: 'Products' })).toBeVisible();

    // Test URL state for filtering
    await page.selectOption('select[name="category"]', 'electronics');
    await expect(page).toHaveURL('/products?category=electronics');

    // Verify filtered results (Server Component re-rendered)
    const products = page.locator('[data-testid="product-card"]');
    await expect(products).toHaveCount(5);
  });

  test('should handle Server Action form submission', async ({ page }) => {
    await page.goto('/products/new');

    // Fill form
    await page.fill('input[name="name"]', 'New Product');
    await page.fill('input[name="price"]', '99.99');

    // Submit Server Action
    await page.click('button[type="submit"]');

    // Verify redirect and revalidation
    await expect(page).toHaveURL('/products');
    await expect(page.getByText('New Product')).toBeVisible();
  });
});
```

### Testing Server Actions Directly

```javascript
// e2e/server-actions.spec.ts
test('should update product via Server Action', async ({ page }) => {
  await page.goto('/products/1/edit');

  // Intercept Server Action response
  const responsePromise = page.waitForResponse(
    response => response.url().includes('_action')
  );

  await page.fill('input[name="name"]', 'Updated Name');
  await page.click('button[type="submit"]');

  const response = await responsePromise;
  expect(response.status()).toBe(200);

  // Verify the page reflects the update
  await expect(page.getByText('Updated Name')).toBeVisible();
});
```

## 2. Component Testing

### Setting Up Vitest for Next.js

```javascript
// vitest.config.ts
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./test/setup.ts'],
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './'),
    },
  },
});
```

```javascript
// test/setup.ts
import { expect, afterEach } from 'vitest';
import { cleanup } from '@testing-library/react';
import * as matchers from '@testing-library/jest-dom/matchers';

expect.extend(matchers);

afterEach(() => {
  cleanup();
});
```

### Testing Client Components

```javascript
// __tests__/components/Counter.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Counter } from '@/components/Counter';

describe('Counter', () => {
  it('increments count when button is clicked', () => {
    render(<Counter initialCount={0} />);

    const button = screen.getByRole('button', { name: /increment/i });
    expect(screen.getByText('Count: 0')).toBeInTheDocument();

    fireEvent.click(button);
    expect(screen.getByText('Count: 1')).toBeInTheDocument();
  });
});
```

### Testing Components with Hooks

```javascript
// __tests__/components/SearchBar.test.tsx
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SearchBar } from '@/components/SearchBar';
import { useRouter, useSearchParams } from 'next/navigation';

// Mock Next.js navigation
vi.mock('next/navigation', () => ({
  useRouter: vi.fn(),
  useSearchParams: vi.fn(),
}));

describe('SearchBar', () => {
  it('updates URL params on search', async () => {
    const push = vi.fn();
    const user = userEvent.setup();

    useRouter.mockReturnValue({ push });
    useSearchParams.mockReturnValue(new URLSearchParams());

    render(<SearchBar />);

    const input = screen.getByRole('searchbox');
    await user.type(input, 'test query');
    await user.click(screen.getByRole('button', { name: /search/i }));

    await waitFor(() => {
      expect(push).toHaveBeenCalledWith('?q=test+query');
    });
  });
});
```

## 3. Testing Server Components

Server Components are tricky to unit test. Best practices:

### Option 1: Test as Async Functions

```javascript
// __tests__/components/ProductList.test.tsx
import { render } from '@testing-library/react';
import { ProductList } from '@/app/products/ProductList';

// Mock the data fetching
vi.mock('@/lib/db', () => ({
  getProducts: vi.fn(() => Promise.resolve([
    { id: 1, name: 'Product 1', price: 99 },
    { id: 2, name: 'Product 2', price: 199 },
  ])),
}));

describe('ProductList Server Component', () => {
  it('renders products from database', async () => {
    // Server Components return JSX directly
    const jsx = await ProductList({ category: 'all' });

    // Convert to HTML for testing
    const { container } = render(jsx);

    expect(container.textContent).toContain('Product 1');
    expect(container.textContent).toContain('Product 2');
  });
});
```

### Option 2: Integration Tests with Next.js Test Mode

```javascript
// __tests__/integration/products.test.ts
import { createMocks } from 'node-mocks-http';
import { GET } from '@/app/api/products/route';

describe('/api/products', () => {
  it('returns products', async () => {
    const { req, res } = createMocks({
      method: 'GET',
    });

    await GET(req);

    expect(res._getStatusCode()).toBe(200);
    const json = JSON.parse(res._getData());
    expect(json).toHaveLength(2);
  });
});
```

## 4. Testing Server Actions

```javascript
// __tests__/actions/productActions.test.ts
import { createProduct, updateProduct } from '@/app/actions/products';
import { db } from '@/lib/db';

vi.mock('@/lib/db', () => ({
  db: {
    insert: vi.fn(),
    update: vi.fn(),
  },
}));

describe('Product Server Actions', () => {
  it('creates a product', async () => {
    const formData = new FormData();
    formData.append('name', 'Test Product');
    formData.append('price', '99.99');

    await createProduct(formData);

    expect(db.insert).toHaveBeenCalledWith({
      name: 'Test Product',
      price: 99.99,
    });
  });

  it('validates input', async () => {
    const formData = new FormData();
    formData.append('name', ''); // Invalid

    const result = await createProduct(formData);

    expect(result.errors).toBeDefined();
    expect(result.errors.name).toContain('Required');
  });
});
```

## 5. Testing Patterns for Next.js Features

### Testing Loading States

```javascript
// e2e/loading.spec.ts
test('shows loading state during navigation', async ({ page }) => {
  await page.goto('/products');

  // Trigger navigation that causes loading
  const navigationPromise = page.click('a[href="/products/slow"]');

  // Check loading UI appears
  await expect(page.getByText('Loading...')).toBeVisible();

  await navigationPromise;

  // Check loading UI disappears
  await expect(page.getByText('Loading...')).not.toBeVisible();
});
```

### Testing Error Boundaries

```javascript
// e2e/error-handling.spec.ts
test('displays error boundary on server error', async ({ page }) => {
  // Mock server error
  await page.route('**/products/*', route => {
    route.abort('failed');
  });

  await page.goto('/products/1');

  // Verify error.tsx UI
  await expect(page.getByText('Something went wrong!')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
});
```

### Testing Streaming/Suspense

```javascript
// e2e/streaming.spec.ts
test('streams content progressively', async ({ page }) => {
  await page.goto('/dashboard');

  // Fast data appears first
  await expect(page.getByText('User Profile')).toBeVisible();

  // Slow data streams in later
  await expect(page.getByText('Loading analytics...')).toBeVisible();
  await expect(page.getByText('Analytics Data')).toBeVisible({ timeout: 5000 });
});
```

## 6. API Mocking with MSW

```javascript
// mocks/handlers.ts
import { http, HttpResponse } from 'msw';

export const handlers = [
  http.get('/api/external/weather', () => {
    return HttpResponse.json({
      temperature: 72,
      condition: 'sunny',
    });
  }),
];

// mocks/server.ts
import { setupServer } from 'msw/node';
import { handlers } from './handlers';

export const server = setupServer(...handlers);

// test/setup.ts
import { server } from '@/mocks/server';

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

## 7. Testing Best Practices Checklist

### DO:
✅ **Prioritize E2E tests** for Server Components and Server Actions
✅ **Test user flows** rather than implementation details
✅ **Use data-testid** attributes for reliable element selection
✅ **Test with real database** in CI/CD (use Docker containers)
✅ **Mock at the network level** (MSW) rather than module level
✅ **Test accessibility** with Playwright's accessibility APIs
✅ **Run tests in parallel** for faster feedback
✅ **Use GitHub Actions** for CI with caching

### DON'T:
❌ **Don't unit test Server Components extensively** - E2E is more valuable
❌ **Don't mock Next.js internals** - test the real behavior
❌ **Don't test implementation details** - focus on user behavior
❌ **Don't skip E2E tests** because they're "slow" - they catch real bugs
❌ **Don't test styled components** in isolation - test complete features

## 8. CI/CD Configuration

```yaml
# .github/workflows/test.yml
name: Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s

    steps:
      - uses: actions/checkout@v3

      - uses: actions/setup-node@v3
        with:
          node-version: '20'
          cache: 'npm'

      - run: npm ci

      - name: Unit Tests
        run: npm run test:unit

      - name: Install Playwright
        run: npx playwright install --with-deps

      - name: E2E Tests
        run: npm run test:e2e
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test

      - uses: actions/upload-artifact@v3
        if: always()
        with:
          name: playwright-report
          path: playwright-report/
```

## Testing Strategy Summary

For Next.js v15 apps:
1. **60% E2E tests** - Critical user flows, Server Components, Server Actions
2. **30% Integration tests** - API routes, database operations, auth flows
3. **10% Unit tests** - Utility functions, complex business logic, Client Components

Remember: Server Components and Server Actions make traditional unit testing less valuable. Focus on testing real user behavior through E2E tests, and your app will be more reliable with less test maintenance overhead.

---

Can we make it mostly frontend by running the data pipeline on our dev machine? Do we need a vector store or LLM APIs for any of the features?

---

Short answer:
Yeah, you can absolutely make this **mostly frontend + static data** and **you don’t need a vector store or runtime LLM** unless you want fancy “ask-anything” semantic search or chat.

Let’s zoom out and keep it in modern Next.js brain mode.

---

## 1. Architecture style: “LLM/ML in the data pipeline, static-ish Next.js app”

Think of two totally separate worlds:

### World A – Offline data pipeline (your dev machine / backend jobs)

Use Python + whatever:

* Scrape / download submissions
* Extract text + metadata
* Run topic modeling / clustering
* Run LLMs to:

  * Label themes
  * Tag issues, groups, articles
  * Extract law & event references
  * Generate per-country / per-theme summaries

Then **materialize everything into JSON** that looks like:

* `data/overview.json`
* `data/countries/index.json`
* `data/countries/[code].json`
* `data/themes/index.json`
* `data/themes/[slug].json`
* `data/laws.json`
* Maybe `data/paragraphs/index.jsonl` if you want deep linking

Commit those into the repo or publish them into object storage.

You burn the LLM/ML time once, version it, and ship it like any other dataset. Runtime is cheap as chips.

---

### World B – Next.js app (RSC-first, basically a pretty viewer)

Now Next.js 15 comes in as a **read-only explorer**:

* **Server Components** read from the filesystem (or S3) directly:

  ```ts
  import fs from 'node:fs/promises';
  import path from 'node:path';

  const dataDir = path.join(process.cwd(), 'data');

  export default async function CountryPage({ params }) {
    const file = await fs.readFile(
      path.join(dataDir, 'countries', `${params.code}.json`),
      'utf8'
    );
    const country = JSON.parse(file);
    return <CountryDashboard country={country} />;
  }
  ```

* No DB, no API routes, no React Query, no SWR.

* Just **RSC + file reads** + a few `'use client'` components for charts and filters.

* You can still deploy to Vercel / Node — it’s technically “server-rendered”, but functionally it’s a static viewer for static data.

If you want *pure* static hosting (no Node server at all), you can:

* Pre-generate pages with `output: 'export'` + `next export` style or
* Host JSON in `public/` and fetch in client components.
  That’s more SPA-ish, though, and slightly against your nice server-first manifesto. The server-reads-JSON approach is the sweet spot.

---

## 2. Do you need a vector store?

For the **features we discussed so far (charts, filters, dashboards, law explorer)**:

* Theme frequencies
* Country dashboards
* Groups/issue breakdowns
* Law/event lists with filters
* Pre-written summaries and quotes

👉 **No, you don’t need a vector store.**

You can:

* Precompute everything into tidy JSON tables.
* Use simple in-memory filtering / grouping in your pipeline.
* Let Next.js just display that pre-grouped data.

A vector store only really earns its keep if you want:

* **Semantic search:** “Show me submissions where CSOs talk about racist algorithms in hiring” even if the words don’t literally match.
* **“Find similar paragraphs”**: “Show me other paragraphs like this one.”
* **Dynamic, arbitrary queries** over text that you didn’t pre-bucket.

Even *then* you could:

* Precompute embeddings offline and:

  * Store them as arrays in JSON, or
  * Stick them in SQLite/pgvector.
* Implement a tiny `cosineSimilarity` search in a Server Component (for modest data sizes) without spinning up a whole “RAG stack”.

So: vector store = optional upgrade for semantic UX, not required for the storytelling dashboards.

---

## 3. Do you need LLM APIs at runtime?

Again: **only if you want truly dynamic interactions.**

You *don’t* need runtime LLM calls for:

* Charts and metrics (they’re just numbers)
* Law / event list
* Per-country / per-theme summaries (precomputed)
* Static “insight cards” baked during the pipeline

You *would* want runtime LLM if you add features like:

* “Ask this dataset anything” chat:

  * User enters arbitrary question → you do semantic search + LLM answer.
* “Generate a summary of exactly what I’ve filtered to on screen right now”.
* “Compare country A and B on policing issues in CSO submissions”.

Pattern then becomes:

* Keep all the dashboards static-ish.
* Have **one dedicated Q&A route** that:

  * Does semantic retrieval against your docs.
  * Calls OpenAI (or similar) at runtime.
* Everything else still runs just on JSON.

So you can keep the main site **zero-runtime-LLM** and bolt on a “Chat with the CERD submissions” widget later if you want.

---

## 4. Suggested minimal architecture for what you’ve described so far

If we’re strict about your Next.js v15 principles and your question:

> Can we make it mostly frontend by running the data pipeline on our dev machine?
> Do we need a vector store or LLM APIs for any of the features?

My proposal:

### Data pipeline (offline, scripted)

* Python + scikit-learn + spaCy + LLM APIs:

  * Extract → Tag → Cluster → Summarize → Extract laws/events
* Output a **small normalized data model** in JSON:

  * `overview`
  * `countries`
  * `themes`
  * `laws`
  * `submissions/paragraphs` (optional)

### Next.js app

* **RSC pages** that:

  * Read from JSON files with `fs` (no DB, no API).
  * Compose them into dashboards.
* **Client components** only for:

  * Chart libraries
  * Map interactivity
  * Filter controls (which manipulate URL search params)
* **State model**:

  * URL search params for filters
  * Minimal component state for UI niceties
  * No React Query, no Redux, no Zustand.

### Vector store + runtime LLM

* **Not needed** for base v1 (descriptive dashboards + static narratives).
* Optional v2 upgrade for:

  * Semantic search
  * “Ask a question about the submissions” UI.

---

So yeah: run all the heavy ML/LLM shit in your pipeline, commit JSON, and let Next.js be a glorified storytelling shell on top. Ship almost no runtime complexity, and you still get a very rich, very nerdy window into what civil society is shouting at CERD.


Let's use shadcn for components. Those can be installed using `pnpm dlx shadcn@latest add button`

shadcn has already been initialized in the project in the `cerd/` directory where there is a fresh Next.js project.