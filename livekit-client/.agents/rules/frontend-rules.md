# Frontend Coding Rules (`livekit-client`)

Always follow these rules when writing or updating code in `livekit-client`:

1. **TypeScript Only:** Use TypeScript (`.ts`, `.tsx`) everywhere with strict types.
2. **Arrow Functions Only:** Define all components, handlers, and helper functions using arrow functions (`const MyComponent = () => { ... }`). Do not use the `function` keyword.
3. **No Custom Hooks:** Do not create custom React hooks (`use...`). Use built-in React hooks (`useState`, `useEffect`, etc.) and library hooks (such as LiveKit's `useVoiceAssistant`, `useLocalParticipant`) directly inside components.
4. **Single Root Style File:** Keep all CSS styles in a single style file at the root of the frontend project (`livekit-client/style.css`). Do not create per-component CSS files or extra stylesheets.
5. **Single Types File:** Keep all TypeScript `type`s and `interface`s in a single file (`livekit-client/src/types.ts`). Do not declare inline interfaces or types inside component files.
