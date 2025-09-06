# QAT Frontend Application

## Component Architecture

This application follows Angular's standalone component architecture with a modular structure, implementing the latest Figma design.

### Directory Structure

```
src/app/
├── components/
│   ├── header/
│   │   ├── header.component.ts
│   │   ├── header.component.html
│   │   └── header.component.scss
│   └── testing-section/
│       ├── testing-section.component.ts
│       ├── testing-section.component.html
│       └── testing-section.component.scss
├── shared/
│   └── interfaces/
│       └── test.interface.ts
├── app.ts
├── app.html
├── app.scss
└── README.md
```

### Components

#### HeaderComponent (`app-header`)
- **Purpose**: Displays the application header with logo and user profile
- **Features**: 
  - QAT logo with gradient background
  - User information display
  - Responsive design
- **Angular Material**: Uses `MatToolbar`, `MatAvatar`, `MatIcon`

#### TestingSectionComponent (`app-testing-section`)
- **Purpose**: Main testing workflow section with action cards
- **Features**:
  - Dynamic card generation from data
  - Three card types: Master Branch, Feature Branch, Start New Test
  - Gradient backgrounds with proper spacing
  - Interactive buttons with custom colors
- **Angular Material**: Uses `MatCard`, `MatButton`, `MatIcon`

### Shared Interfaces

#### TestingCard
```typescript
interface TestingCard {
  id: string;
  title: string;
  description: string;
  icon: string;
  buttonText: string;
  type: 'primary' | 'secondary';
  gradient: string;
  borderColor: string;
  buttonColor: string;
  iconBgColor: string;
}
```

### Design Specifications

#### Layout
- **Container Width**: 1272px max-width
- **Header Height**: 73px
- **Card Width**: 670px max-width
- **Spacing**: 24px gap between cards
- **Padding**: 26px internal card padding

#### Colors
- **Primary Blue**: #2563EB (Start Test button)
- **Secondary Purple**: #9333EA (Feature Branch button)
- **Cyan**: #33EAEA (Master Branch button)
- **Background**: #F9FAFB
- **Text Primary**: #111827
- **Text Secondary**: #4B5563

#### Gradients
- **Purple Cards**: linear-gradient(90deg, rgba(250, 245, 255, 1) 0%, rgba(245, 243, 255, 1) 100%)
- **Blue Card**: linear-gradient(90deg, rgba(239, 246, 255, 1) 0%, rgba(238, 242, 255, 1) 100%)

### Key Features

1. **Standalone Components**: All components are standalone for better tree-shaking
2. **Type Safety**: Strong typing with TypeScript interfaces
3. **Angular Material**: Consistent UI using Material Design components
4. **Responsive Design**: Mobile-first approach with breakpoints
5. **Modular Architecture**: Easy to maintain and extend
6. **Figma Compliance**: Exact match to the latest Figma design

### Styling

- Uses SCSS for component-specific styles
- Follows Angular Material design principles
- Custom gradients and colors matching the Figma design
- Responsive breakpoints for mobile devices
- Proper spacing and layout matching design specifications

### Development

To add new components:
1. Create a new directory in `components/`
2. Follow the naming convention: `component-name.component.ts`
3. Import necessary Angular Material modules
4. Use shared interfaces for type safety
5. Add component to main app imports

### Testing

Each component can be tested independently using Angular's testing utilities. The modular structure makes it easy to write unit tests for individual components.
