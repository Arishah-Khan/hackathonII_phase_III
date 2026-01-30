'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { Task } from '@/types/task';
import { useTaskActions } from '@/hooks/use-task-actions';
import LoadingSpinner from '@/components/common/loading-spinner';
import ErrorMessage from '@/components/common/error-message';
import TaskList from '@/components/task/task-list';
import { Button } from '@/components/ui/button';
import { Modal } from '@/components/ui/modal';
import TaskForm from '@/components/ui/form/task-form';
import BulkTaskForm from '@/components/ui/form/bulk-task-form';
import ErrorBoundary from '@/components/common/error-boundary';
import { ChatWidget } from '@/components/chat/chat-widget';

export default function DashboardPage() {
  const router = useRouter();
  const { isAuthenticated, user } = useAuth();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showBulkCreateModal, setShowBulkCreateModal] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  const userName = user?.name || user?.email?.split('@')[0] || 'User';

  const {
    loading,
    error,
    getTasks,
    createTask,
    createBulkTasks,
    updateTask,
    toggleTaskCompletion,
    deleteTask
  } = useTaskActions();

  // Check authentication on component mount
  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, router]);

  // Fetch tasks on component mount (only if authenticated)
  useEffect(() => {
    if (isAuthenticated) {
      const fetchTasks = async () => {
        try {
          const fetchedTasks = await getTasks();
          setTasks(fetchedTasks);
        } catch (err) {
          console.error('Error fetching tasks:', err);
        }
      };

      fetchTasks();
    }
  }, [isAuthenticated]);

  const handleToggleTask = async (id: number) => {
    try {
      const updatedTask = await toggleTaskCompletion(id);
      setTasks(prevTasks =>
        prevTasks.map(task =>
          task.id === id ? updatedTask : task
        )
      );
    } catch (err) {
      console.error('Error toggling task:', err);
    }
  };

  const handleDeleteTask = async (id: number) => {
    try {
      await deleteTask(id);
      setTasks(prevTasks => prevTasks.filter(task => task.id !== id));
    } catch (err) {
      console.error('Error deleting task:', err);
    }
  };

  const handleEditTask = (task: Task) => {
    if (task.id === 0) {
      // This is a new task, open the create modal
      setEditingTask(null);
      setShowCreateModal(true);
    } else {
      // This is an existing task, open the edit modal
      setEditingTask(task);
      setShowCreateModal(true);
    }
  };

  const handleCreateTask = async (taskData: any) => {
    try {
      if (editingTask) {
        // Update existing task
        const updatedTask = await updateTask(editingTask.id, taskData);
        setTasks(prevTasks =>
          prevTasks.map(task =>
            task.id === editingTask.id ? updatedTask : task
          )
        );
      } else {
        // Create new task
        const createdTask = await createTask(taskData);
        setTasks(prevTasks => [createdTask, ...prevTasks]);
      }
      setShowCreateModal(false);
      setEditingTask(null);
    } catch (err) {
      console.error('Error saving task:', err);
    }
  };

  const handleBulkCreateTasks = async (tasksData: any[]) => {
    try {
      // Create multiple tasks
      const createdTasks = await createBulkTasks(tasksData);
      setTasks(prevTasks => [...createdTasks, ...prevTasks]);
      setShowBulkCreateModal(false);
    } catch (err) {
      console.error('Error creating tasks:', err);
    }
  };

  // Calculate task stats
  const completedTasks = tasks.filter(task => task.completed).length;
  const pendingTasks = tasks.filter(task => !task.completed).length;
  const totalTasks = tasks.length;

  if (!isAuthenticated) {
    return null; // Will redirect in useEffect
  }

  return (
    <>
    <ErrorBoundary>
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <LoadingSpinner size="lg" />
        </div>
      ) : error ? (
        <div className="max-w-2xl mx-auto">
          <ErrorMessage message={error} />
        </div>
      ) : (
      <div className="space-y-6">
        {/* Welcome Section */}
        <div className="bg-[#1B2A41]/60 rounded-2xl border border-[#324A5F] p-6">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold text-white mb-2">
                Welcome back, <span className="text-[#4ECDC4]">{userName}</span>!
              </h1>
              <p className="text-[#CCC9DC]/60">
                Manage your tasks and stay productive. You can also chat with AI assistant for help.
              </p>
            </div>
            <div className="flex space-x-3">
              <Button
                variant="secondary"
                onClick={() => setShowBulkCreateModal(true)}
              >
                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
                Bulk Create
              </Button>
              <Button
                variant="primary"
                onClick={() => setShowCreateModal(true)}
              >
                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                New Task
              </Button>
            </div>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {/* Total Tasks */}
          <div className="bg-[#1B2A41]/60 rounded-xl border border-[#324A5F] p-5 hover:border-[#5B9BD5]/50 transition-all">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[#CCC9DC]/60 text-sm mb-1">Total Tasks</p>
                <p className="text-3xl font-bold text-white">{totalTasks}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-[#5B9BD5]/20 flex items-center justify-center">
                <svg className="w-6 h-6 text-[#5B9BD5]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
            </div>
          </div>

          {/* Completed Tasks */}
          <div className="bg-[#1B2A41]/60 rounded-xl border border-[#324A5F] p-5 hover:border-[#4ECDC4]/50 transition-all">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[#CCC9DC]/60 text-sm mb-1">Completed</p>
                <p className="text-3xl font-bold text-[#4ECDC4]">{completedTasks}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-[#4ECDC4]/20 flex items-center justify-center">
                <svg className="w-6 h-6 text-[#4ECDC4]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>

          {/* Pending Tasks */}
          <div className="bg-[#1B2A41]/60 rounded-xl border border-[#324A5F] p-5 hover:border-[#FFB347]/50 transition-all">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[#CCC9DC]/60 text-sm mb-1">Pending</p>
                <p className="text-3xl font-bold text-[#FFB347]">{pendingTasks}</p>
              </div>
              <div className="w-12 h-12 rounded-xl bg-[#FFB347]/20 flex items-center justify-center">
                <svg className="w-6 h-6 text-[#FFB347]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        {/* Task List Section */}
        <div className="bg-[#1B2A41]/60 rounded-2xl border border-[#324A5F] p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <svg className="w-5 h-5 text-[#5B9BD5]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 10h16M4 14h16M4 18h16" />
              </svg>
              Your Tasks
            </h2>
            {totalTasks > 0 && (
              <span className="text-sm text-[#CCC9DC]/60 bg-[#0C1821] px-3 py-1 rounded-full border border-[#324A5F]">
                {completedTasks} of {totalTasks} completed
              </span>
            )}
          </div>

          <TaskList
            tasks={tasks}
            onToggle={handleToggleTask}
            onDelete={handleDeleteTask}
            onEdit={handleEditTask}
          />
        </div>

        {/* Create/Edit Task Modal */}
        <Modal
          isOpen={showCreateModal}
          onClose={() => {
            setShowCreateModal(false);
            setEditingTask(null);
          }}
          title={editingTask ? 'Edit Task' : 'Create New Task'}
        >
          <TaskForm
            task={editingTask ?? undefined}
            onSubmit={handleCreateTask}
            onCancel={() => {
              setShowCreateModal(false);
              setEditingTask(null);
            }}
          />
        </Modal>

        {/* Bulk Create Task Modal */}
        <Modal
          isOpen={showBulkCreateModal}
          onClose={() => setShowBulkCreateModal(false)}
          title="Create Multiple Tasks"
        >
          <BulkTaskForm
            onSubmit={handleBulkCreateTasks}
            onCancel={() => setShowBulkCreateModal(false)}
          />
        </Modal>
      </div>
      )}
    </ErrorBoundary>

    {/* Chat Widget - positioned outside ErrorBoundary to remain accessible */}
    <ChatWidget />
  </>
  );
}
