# 🎨 Animation System Guide

The **Calendar & Document AI Suite** features a cinematic and highly responsive animation system built with **Framer Motion** and **Tailwind CSS**. This guide explains the key animation patterns used to create the "Fantastic Animation Flow."

## 🚀 Core Animation Patterns

### 1. Staggered Entrance (Dashboard)
Upon login, the dashboard elements do not pop in at once. They use a staggered entrance:
- **Sidebar**: Slides in from the left (`x: -20` to `0`).
- **Header**: Drops from the top with a fade-in.
- **Main Content**: Rises from the bottom with a 0.2s delay.
*Implementation: `containerVariants` and `itemVariants` in `Dashboard.jsx`.*

### 2. Layout Transitions (Tab Switching)
Switching between Calendar, Documents, and Settings uses `AnimatePresence` for smooth exit/entry:
- **Exit**: The previous tab fades and blurs out (`filter: blur(10px)`).
- **Entry**: The new tab slides up and clears.
- **Shared Layout**: The active indicator in the sidebar uses `layoutId="activeTabBackground"` to physically slide between buttons.

### 3. Spring-Based Modals
Modals use physics-based motion instead of standard linear transitions:
- **Entrance**: Scale from 0.9 to 1.0 with a "bounce" effect.
- **Backdrop**: Uses `backdrop-blur-sm` with a gradual opacity fade.
*Implementation: `motion.div` with `type: "spring"` in `Common.jsx`.*

### 4. Processing Indicators (AI Analysis)
When a document is in the `processing` state:
- **Shimmer Effect**: A CSS-based gradient shimmer flows across the progress bar.
- **Pulse Badge**: The "ANALYZING" text pulses to indicate active ML background tasks.

### 5. Interaction Polish
- **Hover Lift**: Cards (SectionCards) lift by `-8px` on hover with a spring transition.
- **Toast Notifications**: Slide in from the right edge with a scale-up effect and auto-exit logic.

## 🛠️ Technology Stack

- **Framer Motion**: Used for complex layout animations and spring physics.
- **Tailwind CSS Animate**: Used for simple entrance keyframes.
- **CSS Keyframes**: Custom `fadeInUp` and `slideInLeft` defined in `globals.css`.

## 💡 Maintenance
To modify global timings, update the `transition` prop in `Dashboard.jsx`. For global keyframes, refer to `frontend/src/styles/globals.css`.

---
**Status**: ✅ Optimized for 60FPS Performance
**Library**: Framer Motion 10.x+
**Theme**: Dark Cyan / Glassmorphism