<template>
  <div class="min-h-screen bg-gray-100 dark:bg-gray-900">
    <!-- 顶部搜索栏（常驻） -->
    <header class="bg-white dark:bg-gray-800 shadow-sm sticky top-0 z-10">
      <div class="container mx-auto px-4 py-3">
        <!-- 搜索框 -->
        <div class="flex space-x-3">
          <input type="text" v-model="searchQuery" placeholder="搜索文件名..."
            class="flex-1 px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 dark:bg-gray-700 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200"
            @keyup.enter="searchFiles" />
          <button @click="searchFiles"
            class="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800 transition-all duration-200 flex items-center justify-center whitespace-nowrap">
            搜索
          </button>
        </div>
      </div>
    </header>


    <!-- 文件列表 -->
    <main class="container mx-auto px-4 py-4">
      <div v-if="loading" class="flex justify-center items-center h-64">
        <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-blue-500"></div>
      </div>

      <div v-else-if="error" class="text-center py-12">
        <p class="text-red-500 dark:text-red-400 mb-4">{{ error }}</p>
        <button @click="fetchFiles"
          class="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800">
          重试
        </button>
      </div>

      <div v-else-if="files.length === 0" class="text-center py-12">
        <div class="flex flex-col items-center">
          <svg xmlns="http://www.w3.org/2000/svg" class="h-16 w-16 text-gray-400 dark:text-gray-500 mb-4" fill="none"
            viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <p class="text-gray-500 dark:text-gray-400">暂无文件</p>
        </div>
      </div>

      <!-- 文件列表网格 -->
      <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <a v-for="file in files" :key="file.id" :href="file.url" target="_blank" rel="noopener noreferrer"
          class="bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden hover:shadow-md transition-shadow block">
          <!-- 文件图片 -->
          <div class="h-40 bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
            <!-- 图片文件 -->
            <img v-if="isImageFile(file.filename)" :src="file.url" :alt="file.filename"
              class="max-w-full max-h-full object-contain" />

            <!-- 其他文件 -->
            <div v-else class="text-gray-500 dark:text-gray-400 flex items-center justify-center">
              <!-- 简化的文件图标 -->
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path
                  d="M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z"
                  stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
                <path d="M14 2V8H20" stroke="currentColor" stroke-width="2" stroke-linecap="round"
                  stroke-linejoin="round" />
                <path d="M16 13H8" stroke="currentColor" stroke-width="2" stroke-linecap="round"
                  stroke-linejoin="round" />
                <path d="M16 17H8" stroke="currentColor" stroke-width="2" stroke-linecap="round"
                  stroke-linejoin="round" />
                <path d="M10 9H8" stroke="currentColor" stroke-width="2" stroke-linecap="round"
                  stroke-linejoin="round" />
              </svg>
            </div>
          </div>

          <!-- 文件信息 -->
          <div class="p-3">
            <h3 class="font-medium text-gray-900 dark:text-white truncate text-sm">{{ file.filename }}</h3>
            <div class="flex justify-between items-center mt-2">
              <span class="text-xs text-gray-500 dark:text-gray-400">{{ formatFileSize(file.size) }}</span>
              <span class="text-xs text-blue-500 dark:text-blue-400">点击查看</span>
            </div>
          </div>
        </a>
      </div>

      <!-- 分页 -->
      <div v-if="!loading && files.length > 0" class="mt-6 flex justify-center">
        <nav class="flex items-center space-x-1">
          <button @click="changePage(1)" :disabled="currentPage === 1"
            class="px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed text-sm min-w-[70px] text-center">
            首页
          </button>
          <button @click="changePage(currentPage - 1)" :disabled="currentPage === 1"
            class="px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed text-sm min-w-[70px] text-center">
            上一页
          </button>

          <span class="px-3 py-2 text-gray-700 dark:text-gray-300 text-sm font-medium min-w-[80px] text-center">
            {{ currentPage }} / {{ totalPages }}
          </span>

          <button @click="changePage(currentPage + 1)" :disabled="currentPage === totalPages"
            class="px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed text-sm min-w-[70px] text-center">
            下一页
          </button>
          <button @click="changePage(totalPages)" :disabled="currentPage === totalPages"
            class="px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-50 disabled:cursor-not-allowed text-sm min-w-[70px] text-center">
            末页
          </button>
        </nav>
      </div>
    </main>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

// 响应式数据
const files = ref([]);
const loading = ref(false);
const error = ref('');
const searchQuery = ref('');
const currentPage = ref(1);
const pageSize = ref(20);
const totalPages = ref(1);
const totalFiles = ref(0);



// 计算属性
const isImageFile = (filename) => {
  const imageExtensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg'];
  return imageExtensions.some(ext => filename.toLowerCase().endsWith(ext));
};


// 方法
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const fetchFiles = async (page = 1, search = '') => {
  loading.value = true;
  error.value = '';

  try {
    // 确保page是一个数字
    const pageNum = typeof page === 'number' ? page : 1;

    const params = new URLSearchParams({
      page: pageNum.toString(),
      page_size: pageSize.value.toString()
    });

    if (search) {
      params.append('filename', search);
    }

    // 通过nginx代理访问后端API
    const response = await fetch(`/api/files?${params.toString()}`);

    if (!response.ok) {
      throw new Error('获取文件列表失败');
    }

    const data = await response.json();
    const fileList = data.files || [];

    files.value = fileList;
    currentPage.value = pageNum;
    totalFiles.value = data.pagination?.total || 0;
    totalPages.value = Math.ceil(totalFiles.value / pageSize.value);
  } catch (err) {
    error.value = err.message;
    files.value = [];
  } finally {
    loading.value = false;
  }
};

const searchFiles = () => {
  currentPage.value = 1;
  fetchFiles(1, searchQuery.value);
};

const changePage = (page) => {
  if (page < 1 || page > totalPages.value) return;
  fetchFiles(page, searchQuery.value);
};

// 生命周期钩子
onMounted(() => {
  fetchFiles();
});
</script>
