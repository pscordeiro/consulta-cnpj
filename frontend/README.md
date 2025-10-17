# Frontend Moderno - CNPJ Receita Federal v2.0

## 🎨 Design System Atualizado

O frontend foi completamente redesenhado com as últimas tendências de UI/UX do mercado.

### ✨ Novos Recursos

#### 🌓 Dark Mode
- **Modo escuro por padrão** com tema sofisticado
- **Toggle de tema** no header (Sol/Lua)
- **Cores adaptativas** que funcionam perfeitamente em ambos os modos
- **Transições suaves** entre temas

#### 🎭 Design Moderno
- **Glassmorphism**: Cards com efeito de vidro fosco e backdrop blur
- **Gradientes sutis**: Backgrounds com gradientes radiais suaves
- **Shadows elevadas**: Sombras mais pronunciadas para depth
- **Rounded corners**: Border radius maiores para visual moderno
- **Micro-interações**: Animações e hover effects em todos os elementos

#### 🎯 Componentes Estilizados

**Botões:**
- `btn-modern-primary`: Botão primário com shadow e scale hover
- `btn-modern-secondary`: Botão com border e hover effect
- `btn-modern-ghost`: Botão transparente com hover background

**Cards:**
- `glass-card`: Card com glassmorphism effect
- `modern-card`: Card moderno com hover scale
- `stat-card`: Card de estatísticas com gradientes

**Inputs:**
- `input-modern`: Input com backdrop blur e focus ring
- `textarea-modern`: Textarea estilizada

**Badges:**
- Status badges com ícones do Lucide
- Cores adaptativas para dark/light mode
- Bordas e backgrounds semi-transparentes

#### 🔤 Tipografia
- **Font weights** bem definidos
- **Tracking** ajustado para melhor legibilidade
- **Hierarchy** clara com tamanhos consistentes

#### 🎨 Paleta de Cores
- **HSL-based**: Sistema de cores baseado em HSL para melhor controle
- **Semantic colors**: primary, secondary, accent, muted, destructive
- **Alpha channels**: Uso extensivo de transparências

### 📦 Tecnologias Utilizadas

```json
{
  "framework": "Nuxt 3",
  "styling": "Tailwind CSS 3.4",
  "icons": "Lucide Vue Next",
  "utilities": {
    "clsx": "Conditional classes",
    "tailwind-merge": "Merge Tailwind classes",
    "class-variance-authority": "Variant management"
  },
  "features": {
    "@nuxtjs/color-mode": "Dark mode support",
    "@vueuse/core": "Vue composition utilities",
    "tailwindcss-animate": "Animation utilities"
  }
}
```

### 🎨 Design Tokens

#### Colors
```css
/* Light Mode */
--background: 0 0% 100%
--foreground: 222.2 84% 4.9%
--primary: 221.2 83.2% 53.3%
--secondary: 210 40% 96.1%

/* Dark Mode */
--background: 222.2 84% 4.9%
--foreground: 210 40% 98%
--primary: 217.2 91.2% 59.8%
--secondary: 217.2 32.6% 17.5%
```

#### Spacing
- Consistent spacing scale (0.5rem increments)
- Responsive padding/margins
- Grid gaps otimizados

#### Animations
```css
/* Available animations */
fade-in: 0.5s ease-out
slide-in: 0.3s ease-out
pulse-glow: 2s infinite
accordion-down/up: 0.2s ease-out
```

### 🚀 Como Usar

#### Instalação
```bash
cd frontend
npm install
```

#### Desenvolvimento
```bash
npm run dev
```
Acesse http://localhost:3000

#### Build
```bash
npm run build
npm run preview
```

### 🎯 Principais Mudanças

#### Before (v1.0)
- Design básico e funcional
- Cores fixas
- CSS tradicional
- Sem dark mode

#### After (v2.0)
- Design moderno e sofisticado
- Sistema de temas completo
- Tailwind CSS + design tokens
- Dark mode nativo
- Ícones Lucide
- Animações suaves
- Glassmorphism
- Gradientes
- Micro-interações

### 📱 Responsividade

Totalmente responsivo com breakpoints:
- **sm**: 640px
- **md**: 768px
- **lg**: 1024px
- **xl**: 1280px
- **2xl**: 1536px

### ♿ Acessibilidade

- **Focus rings** visíveis
- **Contrast ratios** adequados (WCAG AA)
- **Screen reader** friendly
- **Keyboard navigation** completa

### 🔧 Customização

#### Mudar cores do tema
Edite `frontend/assets/css/main.css`:
```css
:root {
  --primary: 221.2 83.2% 53.3%; /* Sua cor aqui */
}
```

#### Adicionar novos componentes
Use as classes utilitárias disponíveis:
```vue
<div class="glass-card p-6">
  <button class="btn-modern-primary">
    Meu Botão
  </button>
</div>
```

### 📚 Estrutura de Componentes

```
components/
├── FieldSelector.vue    # Seletor de campos com design moderno
└── ResultsTable.vue     # Tabela de resultados com paginação

pages/
└── index.vue            # Página principal redesenhada

assets/css/
└── main.css             # Design system completo

lib/
└── utils.ts             # Utility functions (cn helper)
```

### 🎨 Classes CSS Disponíveis

#### Layout
- `gradient-bg`: Background com gradiente sutil
- `glass-card`: Card com glassmorphism
- `modern-card`: Card moderno com hover

#### Botões
- `btn-modern-primary`
- `btn-modern-secondary`
- `btn-modern-ghost`

#### Forms
- `input-modern`
- `textarea-modern`

#### Status
- `status-badge`
- `status-success`
- `status-error`
- `status-warning`

#### Tables
- `table-modern`

#### Stats
- `stat-card`
- `stat-card-label`
- `stat-card-value`

#### Typography
- `section-title`
- `section-description`

### 🎯 Performance

- **Tailwind purge**: CSS otimizado para produção
- **Lazy loading**: Componentes carregados sob demanda
- **Code splitting**: Chunks otimizados
- **Tree shaking**: Apenas código usado é incluído

### 📊 Comparação de Tamanho

**v1.0 (CSS tradicional):**
- CSS: ~50KB
- JS: ~200KB

**v2.0 (Tailwind + Modern):**
- CSS: ~12KB (purged)
- JS: ~220KB (com ícones)

### 🔮 Próximas Melhorias

- [ ] Tema customizável pelo usuário
- [ ] Mais variantes de botões
- [ ] Componentes de formulário adicionais
- [ ] Animações de transição de página
- [ ] Toast notifications
- [ ] Modal dialogs
- [ ] Skeleton loaders

---

## 🎨 Preview das Mudanças

### Header
- Logo com ícone Database
- Título com gradient text
- Dark mode toggle com ícones Sun/Moon
- Glassmorphism effect

### Input Method Cards
- Cards interativos com hover
- Ícones Lucide (Edit3, Upload)
- Border highlight quando selecionado
- Smooth transitions

### Query Method Selection
- Radio cards estilizados
- Badges para destacar recomendações
- Ícones Zap e Clock
- Visual feedback

### Field Selector
- 4 categorias com cores distintas
- Contadores de seleção
- Checkboxes customizados
- Scrollbar estilizada
- Headers com ícones

### Results Table
- Stats cards com gradientes
- Empty state design
- Tabela com sticky header
- Pagination moderna
- Badges com ícones
- Export buttons

---

**Desenvolvido com ❤️ usando as melhores práticas de UI/UX 2025**
