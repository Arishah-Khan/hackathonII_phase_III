import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        midnight: {
          deep: '#0C1821',
          dark: '#1B2A41',
          slate: '#324A5F',
          light: '#CCC9DC',
        },
        accent: {
          primary: '#5B9BD5',
          secondary: '#7BA3C9',
          success: '#4ECDC4',
          warning: '#FFB347',
          danger: '#E57373',
        }
      },
      backgroundImage: {
        'midnight-gradient': 'linear-gradient(135deg, #0C1821 0%, #1B2A41 50%, #324A5F 100%)',
        'accent-gradient': 'linear-gradient(135deg, #5B9BD5, #7BA3C9)',
      },
    },
  },
  plugins: [],
}
export default config
