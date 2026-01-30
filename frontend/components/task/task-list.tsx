import React, { useState } from 'react';
import TaskItem from '@/components/task/task-item';
import TaskCard from '@/components/task/task-card';
import EmptyState from '@/components/common/empty-state';
import { Task } from '@/types/task';

interface TaskListProps {
  tasks: Task[];
  onToggle: (id: number) => void;
  onDelete: (id: number) => void;
  onEdit: (task: Task) => void;
  viewMode?: 'list' | 'card';
  className?: string;
}

const TaskList: React.FC<TaskListProps> = ({
  tasks,
  onToggle,
  onDelete,
  onEdit,
  viewMode = 'list',
  className = ''
}) => {
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('all');

  // Filter tasks based on selected filter
  const filteredTasks = tasks.filter(task => {
    if (filter === 'active') return !task.completed;
    if (filter === 'completed') return task.completed;
    return true; // 'all'
  });

  // Separate completed and active tasks for display
  const completedTasks = tasks.filter(task => task.completed);
  const activeTasks = tasks.filter(task => !task.completed);

  const hasTasks = tasks.length > 0;
  const hasCompletedTasks = completedTasks.length > 0;
  const hasActiveTasks = activeTasks.length > 0;

  const TaskComponent = viewMode === 'card' ? TaskCard : TaskItem;

  return (
    <div className={`space-y-3 ${className}`}>
      {/* Filter Controls */}
      {hasTasks && (
        <div className="flex justify-end mb-4">
          <div className="inline-flex rounded-xl overflow-hidden border border-[#324A5F]" role="group">
            <button
              type="button"
              className={`px-4 py-2 text-xs font-medium transition-all ${
                filter === 'all'
                  ? 'bg-[#5B9BD5] text-white'
                  : 'bg-[#0C1821] text-[#CCC9DC] hover:bg-[#1B2A41]'
              }`}
              onClick={() => setFilter('all')}
            >
              All
            </button>
            <button
              type="button"
              className={`px-4 py-2 text-xs font-medium border-x border-[#324A5F] transition-all ${
                filter === 'active'
                  ? 'bg-[#5B9BD5] text-white'
                  : 'bg-[#0C1821] text-[#CCC9DC] hover:bg-[#1B2A41]'
              }`}
              onClick={() => setFilter('active')}
            >
              Active
            </button>
            <button
              type="button"
              className={`px-4 py-2 text-xs font-medium transition-all ${
                filter === 'completed'
                  ? 'bg-[#5B9BD5] text-white'
                  : 'bg-[#0C1821] text-[#CCC9DC] hover:bg-[#1B2A41]'
              }`}
              onClick={() => setFilter('completed')}
            >
              Completed
            </button>
          </div>
        </div>
      )}

      {/* Active Tasks */}
      {filter !== 'completed' && hasActiveTasks && (
        <div className="space-y-3">
          {activeTasks.map(task => (
            <TaskComponent
              key={task.id}
              task={task}
              onToggle={onToggle}
              onDelete={onDelete}
              onEdit={onEdit}
            />
          ))}
        </div>
      )}

      {/* Completed Tasks */}
      {filter !== 'active' && hasCompletedTasks && (
        <div className="space-y-3">
          <div className="text-sm text-[#CCC9DC]/50 border-t border-[#324A5F] pt-4 mt-4 flex items-center gap-2">
            <svg className="w-4 h-4 text-[#4ECDC4]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            Completed ({completedTasks.length})
          </div>
          {completedTasks.map(task => (
            <TaskComponent
              key={task.id}
              task={task}
              onToggle={onToggle}
              onDelete={onDelete}
              onEdit={onEdit}
            />
          ))}
        </div>
      )}

      {/* Empty State */}
      {!hasTasks && (
        <EmptyState
          title="No tasks yet"
          description="Get started by creating your first task."
          action={{
            text: 'Create Task',
            onClick: () => onEdit({ id: 0, title: '', completed: false, created_at: new Date().toISOString(), user_id: '1' } as Task)
          }}
        />
      )}

      {/* Filtered Empty State */}
      {hasTasks && filteredTasks.length === 0 && (
        <EmptyState
          title="No tasks found"
          description={`You have no ${filter} tasks.`}
        />
      )}
    </div>
  );
};

export default TaskList;
