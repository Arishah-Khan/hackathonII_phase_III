import React from 'react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

interface TaskItemProps {
  task: import('@/types/task').Task;
  onToggle: (id: number) => void;
  onDelete: (id: number) => void;
  onEdit: (task: import('@/types/task').Task) => void;
  className?: string;
}

const TaskItem: React.FC<TaskItemProps> = ({
  task,
  onToggle,
  onDelete,
  onEdit,
  className = ''
}) => {
  const handleToggle = () => {
    onToggle(task.id);
  };

  const handleDelete = () => {
    onDelete(task.id);
  };

  const handleEdit = () => {
    onEdit(task);
  };

  return (
    <Card className={`p-4 ${className} ${task.completed ? 'bg-[#0C1821]/50 border-[#324A5F]/50' : 'bg-[#0C1821] border-[#324A5F]'}`}>
      <div className="flex items-start gap-4">
        {/* Checkbox */}
        <button
          onClick={handleToggle}
          className={`
            mt-0.5 flex-shrink-0 w-6 h-6 rounded-lg border-2 flex items-center justify-center transition-all
            ${task.completed
              ? 'bg-[#4ECDC4] border-[#4ECDC4]'
              : 'border-[#324A5F] hover:border-[#5B9BD5]'
            }
            focus:outline-none focus:ring-2 focus:ring-[#5B9BD5] focus:ring-offset-2 focus:ring-offset-[#0C1821]
          `}
          aria-checked={task.completed}
          role="checkbox"
        >
          {task.completed && (
            <svg
              className="w-4 h-4 text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2.5}
                d="M5 13l4 4L19 7"
              />
            </svg>
          )}
        </button>

        {/* Task Content */}
        <div className="flex-grow min-w-0">
          <h3
            className={`
              font-medium truncate text-base
              ${task.completed ? 'line-through text-[#CCC9DC]/40' : 'text-white'}
            `}
          >
            {task.title}
          </h3>

          {task.description && (
            <p
              className={`
                text-sm mt-1 overflow-hidden overflow-ellipsis
                ${task.completed ? 'text-[#CCC9DC]/30' : 'text-[#CCC9DC]/60'}
              `}
            >
              {task.description}
            </p>
          )}

          <div className="mt-2 text-xs text-[#CCC9DC]/40 flex items-center gap-1">
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            {new Date(task.created_at).toLocaleDateString()}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex space-x-1">
          <Button
            variant="ghost"
            size="sm"
            onClick={handleEdit}
            className="text-[#CCC9DC]/50 hover:text-[#5B9BD5] hover:bg-[#5B9BD5]/10 p-2"
            aria-label="Edit task"
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
              />
            </svg>
          </Button>

          <Button
            variant="ghost"
            size="sm"
            onClick={handleDelete}
            className="text-[#CCC9DC]/50 hover:text-[#E57373] hover:bg-[#E57373]/10 p-2"
            aria-label="Delete task"
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
              />
            </svg>
          </Button>
        </div>
      </div>
    </Card>
  );
};

export default TaskItem;
