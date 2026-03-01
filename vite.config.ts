import { defineConfig } from "vite";
import uni from "@dcloudio/vite-plugin-uni";

// weapp-tailwindcss: 让 TailwindCSS 在微信小程序中正常工作
// 仅在编译小程序时启用，H5 不需要
const isMP = process.env.UNI_PLATFORM?.startsWith('mp');

const plugins = [uni()];

if (isMP) {
    // 动态导入，避免 H5 编译时加载不必要的依赖
    console.log('🔧 [Vite] Loading weapp-tailwindcss plugin...');
    const { UnifiedViteWeappTailwindcssPlugin } = require('weapp-tailwindcss/vite');
    plugins.push(UnifiedViteWeappTailwindcssPlugin({
        // rem 转 rpx (小程序使用 rpx 单位)
        rem2rpx: true,
    }));
}

// https://vitejs.dev/config/
export default defineConfig({
    plugins,
    base: './', // 确保离线包可以正常加载资源
    css: {
        postcss: {
            plugins: [
                require('tailwindcss')(),
                require('autoprefixer')(),
            ],
        },
    },
    build: {
        sourcemap: false,
    },
});
