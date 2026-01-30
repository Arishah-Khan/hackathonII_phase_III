import React from 'react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-[#1B2A41]/80 border-t border-[#324A5F] py-8 mt-12">
      <div className="container mx-auto px-4">
        <div className="flex flex-col md:flex-row items-center justify-between">
          <div className="flex items-center space-x-2 mb-4 md:mb-0">
            <div className="w-8 h-8 rounded-lg bg-[#5B9BD5] flex items-center justify-center">
              <span className="text-white font-bold text-sm">F</span>
            </div>
            <span className="text-[#CCC9DC]/50 text-sm">
              © {new Date().getFullYear()} FlowTask. All rights reserved.
            </span>
          </div>
          <div className="flex space-x-6">
            <a href="#" className="text-[#CCC9DC]/40 hover:text-[#5B9BD5] text-sm transition-colors">
              Privacy
            </a>
            <a href="#" className="text-[#CCC9DC]/40 hover:text-[#5B9BD5] text-sm transition-colors">
              Terms
            </a>
            <a href="#" className="text-[#CCC9DC]/40 hover:text-[#5B9BD5] text-sm transition-colors">
              Contact
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};
