-- MySQL dump 10.13  Distrib 9.5.0, for Win64 (x86_64)
--
-- Host: localhost    Database: community_service
-- ------------------------------------------------------
-- Server version	9.5.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
SET @MYSQLDUMP_TEMP_LOG_BIN = @@SESSION.SQL_LOG_BIN;
SET @@SESSION.SQL_LOG_BIN= 0;

--
-- GTID state at the beginning of the backup 
--

SET @@GLOBAL.GTID_PURGED=/*!80000 '+'*/ 'd7e14374-26b7-11f1-9fb0-00155ddc2ffb:1-2292';

--
-- Current Database: `community_service`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `community_service` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `community_service`;

--
-- Table structure for table `announcements`
--

DROP TABLE IF EXISTS `announcements`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `announcements` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '公告标题',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '公告内容',
  `summary` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '摘要',
  `author_id` int NOT NULL COMMENT '发布人ID',
  `status` enum('draft','published','archived') COLLATE utf8mb4_unicode_ci DEFAULT 'published' COMMENT '状态',
  `is_top` tinyint(1) DEFAULT '0' COMMENT '是否置顶',
  `whitelist_only` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否仅白名单用户可见',
  `published_at` datetime DEFAULT NULL COMMENT '发布时间',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  `images` varchar(2000) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '图片URL，用逗号分隔',
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`),
  KEY `idx_is_top` (`is_top`),
  KEY `idx_published_at` (`published_at`),
  KEY `author_id` (`author_id`),
  CONSTRAINT `announcements_ibfk_1` FOREIGN KEY (`author_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='公告表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `announcements`
--

LOCK TABLES `announcements` WRITE;
/*!40000 ALTER TABLE `announcements` DISABLE KEYS */;
INSERT INTO `announcements` VALUES (32,'停水公告','下午一点至三点停水','下午',1,'published',0,0,'2026-05-12 03:29:13','2026-05-12 03:29:13',NULL,NULL);
/*!40000 ALTER TABLE `announcements` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `appointment_forms_backup`
--

DROP TABLE IF EXISTS `appointment_forms_backup`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appointment_forms_backup` (
  `id` int NOT NULL AUTO_INCREMENT,
  `applicant_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '预约人姓名',
  `applicant_phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '预约人电话',
  `applicant_email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '预约人邮箱',
  `applicant_department` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '预约人部门',
  `appointment_type` enum('meeting','facility','service','other') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '预约类型',
  `appointment_title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '预约标题',
  `appointment_description` text COLLATE utf8mb4_unicode_ci COMMENT '预约描述',
  `start_date` date NOT NULL COMMENT '开始日期',
  `start_time` time NOT NULL COMMENT '开始时间',
  `end_date` date NOT NULL COMMENT '结束日期',
  `end_time` time NOT NULL COMMENT '结束时间',
  `location` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '预约地点',
  `related_facility` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '相关设施',
  `status` enum('pending','approved','rejected','completed','cancelled') COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '预约状态',
  `handler_id` int DEFAULT NULL COMMENT '处理人ID',
  `handle_note` text COLLATE utf8mb4_unicode_ci COMMENT '处理备注',
  `user_id` int NOT NULL COMMENT '创建用户ID',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  `handled_at` datetime DEFAULT NULL COMMENT '处理时间',
  PRIMARY KEY (`id`),
  KEY `handler_id` (`handler_id`),
  KEY `user_id` (`user_id`),
  KEY `ix_appointment_forms_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appointment_forms_backup`
--

LOCK TABLES `appointment_forms_backup` WRITE;
/*!40000 ALTER TABLE `appointment_forms_backup` DISABLE KEYS */;
/*!40000 ALTER TABLE `appointment_forms_backup` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `appointment_logs_backup`
--

DROP TABLE IF EXISTS `appointment_logs_backup`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `appointment_logs_backup` (
  `id` int NOT NULL AUTO_INCREMENT,
  `appointment_id` int NOT NULL COMMENT '预约ID',
  `user_id` int NOT NULL COMMENT '操作人ID',
  `action` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作类型',
  `old_data` text COLLATE utf8mb4_unicode_ci COMMENT '旧数据',
  `new_data` text COLLATE utf8mb4_unicode_ci COMMENT '新数据',
  `ip_address` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '操作IP',
  `user_agent` text COLLATE utf8mb4_unicode_ci COMMENT '用户代理',
  `created_at` datetime DEFAULT (now()) COMMENT '操作时间',
  PRIMARY KEY (`id`),
  KEY `appointment_id` (`appointment_id`),
  KEY `user_id` (`user_id`),
  KEY `ix_appointment_logs_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `appointment_logs_backup`
--

LOCK TABLES `appointment_logs_backup` WRITE;
/*!40000 ALTER TABLE `appointment_logs_backup` DISABLE KEYS */;
/*!40000 ALTER TABLE `appointment_logs_backup` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `audit_logs`
--

DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `audit_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL COMMENT '操作人ID',
  `username` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '操作人用户名',
  `action` enum('CREATE','UPDATE','DELETE','ASSIGN_ROLE','CHANGE_ROLE','LOGIN','LOGOUT','ACCESS') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作类型',
  `resource_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '资源类型',
  `resource_id` int DEFAULT NULL COMMENT '资源ID',
  `resource_name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '资源名称',
  `old_value` json DEFAULT NULL COMMENT '旧值',
  `new_value` json DEFAULT NULL COMMENT '新值',
  `ip_address` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'IP地址',
  `user_agent` text COLLATE utf8mb4_unicode_ci COMMENT '用户代理',
  `success` tinyint(1) DEFAULT NULL COMMENT '操作是否成功',
  `error_message` text COLLATE utf8mb4_unicode_ci COMMENT '错误信息',
  `created_at` datetime DEFAULT (now()) COMMENT '操作时间',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ix_audit_logs_id` (`id`),
  CONSTRAINT `audit_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `audit_logs`
--

LOCK TABLES `audit_logs` WRITE;
/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
INSERT INTO `audit_logs` VALUES (1,19,'testadmin','CREATE','role',1,'??',NULL,'{\"code\": \"director\", \"name\": \"??\", \"description\": \"????\", \"permissions\": [\"system_manage\", \"user_manage\", \"role_manage\", \"ticket_view\", \"ticket_assign\", \"ticket_approve\", \"ticket_complete\", \"announcement_manage\", \"statistics_view\"], \"miniprogram_port\": \"http://localhost:3002/manager\"}',NULL,NULL,1,NULL,'2026-03-26 14:53:16'),(2,19,'testadmin','CREATE','role',8,'test',NULL,'{\"code\": \"test\", \"name\": \"test\", \"description\": \"test role\", \"permissions\": [\"system_manage\"], \"miniprogram_port\": \"http://localhost:3002/manager\"}',NULL,NULL,1,NULL,'2026-03-26 15:02:22');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `carts`
--

DROP TABLE IF EXISTS `carts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `carts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ix_carts_id` (`id`),
  CONSTRAINT `carts_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `carts`
--

LOCK TABLES `carts` WRITE;
/*!40000 ALTER TABLE `carts` DISABLE KEYS */;
/*!40000 ALTER TABLE `carts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `comments`
--

DROP TABLE IF EXISTS `comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `comments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `sender_id` int NOT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `images` json DEFAULT NULL,
  `type` enum('USER_MSG','SYSTEM_NOTICE') COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `sender_id` (`sender_id`),
  KEY `ix_comments_id` (`id`),
  CONSTRAINT `comments_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `work_orders` (`id`),
  CONSTRAINT `comments_ibfk_2` FOREIGN KEY (`sender_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `comments`
--

LOCK TABLES `comments` WRITE;
/*!40000 ALTER TABLE `comments` DISABLE KEYS */;
/*!40000 ALTER TABLE `comments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dish_categories`
--

DROP TABLE IF EXISTS `dish_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dish_categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `parent_id` int DEFAULT NULL,
  `level` int NOT NULL,
  `sort_order` int NOT NULL,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `parent_id` (`parent_id`),
  KEY `ix_dish_categories_id` (`id`),
  CONSTRAINT `dish_categories_ibfk_1` FOREIGN KEY (`parent_id`) REFERENCES `dish_categories` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dish_categories`
--

LOCK TABLES `dish_categories` WRITE;
/*!40000 ALTER TABLE `dish_categories` DISABLE KEYS */;
INSERT INTO `dish_categories` VALUES (1,'热菜',NULL,1,1,'2026-03-30 21:02:32',NULL),(2,'凉菜',NULL,1,2,'2026-03-30 21:02:32',NULL),(3,'汤品',NULL,1,3,'2026-03-30 21:02:32',NULL),(4,'主食',NULL,1,4,'2026-03-30 21:02:32',NULL),(5,'饮品',NULL,1,5,'2026-03-30 21:02:32',NULL);
/*!40000 ALTER TABLE `dish_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dishes`
--

DROP TABLE IF EXISTS `dishes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dishes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `price` float NOT NULL,
  `category_id` int NOT NULL,
  `status` enum('PUBLISHED','UNPUBLISHED') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'PUBLISHED',
  `image` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `images` json DEFAULT NULL,
  `sales` int NOT NULL DEFAULT '0',
  `stock` int NOT NULL DEFAULT '0',
  `specifications` json DEFAULT NULL,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `category_id` (`category_id`),
  CONSTRAINT `dishes_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `dish_categories` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dishes`
--

LOCK TABLES `dishes` WRITE;
/*!40000 ALTER TABLE `dishes` DISABLE KEYS */;
INSERT INTO `dishes` VALUES (9,'番茄炒蛋','酸甜口',5,1,'PUBLISHED','http://localhost:8000/./uploads/20260409_133434.webp','[]',0,20,'[]','2026-04-09 13:34:36','2026-05-10 12:07:48');
/*!40000 ALTER TABLE `dishes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `entrances`
--

DROP TABLE IF EXISTS `entrances`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `entrances` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '入口名称',
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '入口编码',
  `type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'gate' COMMENT '入口类型(gate/unit/other)',
  `sort_order` int DEFAULT '0' COMMENT '排序序号',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '入口描述',
  `is_deleted` tinyint(1) DEFAULT '0' COMMENT '是否删除',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `idx_entrances_name` (`name`),
  KEY `idx_entrances_type` (`type`),
  KEY `idx_entrances_is_deleted` (`is_deleted`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='入口信息表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `entrances`
--

LOCK TABLES `entrances` WRITE;
/*!40000 ALTER TABLE `entrances` DISABLE KEYS */;
INSERT INTO `entrances` VALUES (1,'东门','east_gate','gate',1,'小区东侧大门',0,'2026-04-28 13:12:42',NULL),(2,'西门','west_gate','gate',2,'小区西侧大门',0,'2026-04-28 13:12:42',NULL),(3,'南门','south_gate','gate',3,'小区南侧大门',0,'2026-04-28 13:12:42',NULL),(4,'北门','north_gate','gate',4,'小区北侧大门',0,'2026-04-28 13:12:42',NULL),(18,'1单元','one','gate',0,'',0,'2026-05-10 15:57:17',NULL);
/*!40000 ALTER TABLE `entrances` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `feedback_categories`
--

DROP TABLE IF EXISTS `feedback_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedback_categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分类名称',
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分类编码',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '分类描述',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `ix_feedback_categories_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feedback_categories`
--

LOCK TABLES `feedback_categories` WRITE;
/*!40000 ALTER TABLE `feedback_categories` DISABLE KEYS */;
INSERT INTO `feedback_categories` VALUES (24,'问题类','problem','问题类反馈','2026-04-15 10:13:07',NULL),(25,'建议类','suggestion','建议类反馈1','2026-04-15 10:13:07','2026-04-22 12:32:09'),(26,'投诉类','complaint','投诉类反馈','2026-04-15 10:13:08',NULL),(27,'其他类','other_main','其他类反馈','2026-04-15 10:13:08',NULL);
/*!40000 ALTER TABLE `feedback_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `feedback_comments`
--

DROP TABLE IF EXISTS `feedback_comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedback_comments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_id` int NOT NULL COMMENT '关联工单ID',
  `user_id` int NOT NULL COMMENT '评论用户ID',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '评论内容',
  `media_urls` json DEFAULT NULL COMMENT '附件图片URL列表',
  `comment_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '评论类型: user/staff/system',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `feedback_id` (`feedback_id`),
  KEY `user_id` (`user_id`),
  KEY `ix_feedback_comments_id` (`id`),
  CONSTRAINT `feedback_comments_ibfk_1` FOREIGN KEY (`feedback_id`) REFERENCES `feedbacks` (`id`),
  CONSTRAINT `feedback_comments_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feedback_comments`
--

LOCK TABLES `feedback_comments` WRITE;
/*!40000 ALTER TABLE `feedback_comments` DISABLE KEYS */;
/*!40000 ALTER TABLE `feedback_comments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `feedback_media`
--

DROP TABLE IF EXISTS `feedback_media`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedback_media` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_id` int NOT NULL COMMENT '关联工单ID',
  `media_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '媒体类型: image/video',
  `file_url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件URL',
  `thumbnail_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '缩略图URL',
  `file_size` int DEFAULT NULL COMMENT '文件大小(字节)',
  `duration` int DEFAULT NULL COMMENT '视频时长(秒)',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `feedback_id` (`feedback_id`),
  KEY `ix_feedback_media_id` (`id`),
  CONSTRAINT `feedback_media_ibfk_1` FOREIGN KEY (`feedback_id`) REFERENCES `feedbacks` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feedback_media`
--

LOCK TABLES `feedback_media` WRITE;
/*!40000 ALTER TABLE `feedback_media` DISABLE KEYS */;
INSERT INTO `feedback_media` VALUES (15,46,'image','http://localhost:8000/uploads/20260415/8f29217488a246b2849a4209b6894337.webp','http://localhost:8000/uploads/20260415/8f29217488a246b2849a4209b6894337.webp',NULL,NULL,'2026-04-15 10:06:51'),(16,47,'image','http://localhost:8000/uploads/20260415/18adbcca87e949b8bb6ab01173fef270.jpg','http://localhost:8000/uploads/20260415/18adbcca87e949b8bb6ab01173fef270.jpg',NULL,NULL,'2026-04-15 10:07:40'),(17,50,'image','http://localhost:8000/uploads/20260416/4dbe8baf99064191913dd548f308bba0.webp','http://localhost:8000/uploads/20260416/4dbe8baf99064191913dd548f308bba0.webp',NULL,NULL,'2026-04-16 09:49:03'),(18,51,'image','http://localhost:8000/uploads/20260416/a1d94873d63f456087f75cc9d6b4550c.jpg','http://localhost:8000/uploads/20260416/a1d94873d63f456087f75cc9d6b4550c.jpg',NULL,NULL,'2026-04-16 09:59:19'),(19,59,'image','wxfile://temp/R-C.jpg','wxfile://temp/R-C.jpg',NULL,NULL,'2026-04-28 13:03:26');
/*!40000 ALTER TABLE `feedback_media` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `feedbacks`
--

DROP TABLE IF EXISTS `feedbacks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedbacks` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_no` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '工单编号',
  `user_id` int NOT NULL COMMENT '提交用户ID',
  `type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '问题类型',
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '问题标题',
  `description` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '问题描述',
  `latitude` float DEFAULT NULL COMMENT '纬度',
  `longitude` float DEFAULT NULL COMMENT '经度',
  `address` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '详细地址',
  `building` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '楼栋',
  `unit` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '单元',
  `room` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '房间号',
  `is_public_area` tinyint(1) DEFAULT '0' COMMENT '是否为公共区域',
  `public_area_name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '公共区域名称',
  `contact_phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '联系电话',
  `contact_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '联系人姓名',
  `status` enum('submitted','assigned','processing','pending_review','completed','rejected') COLLATE utf8mb4_unicode_ci DEFAULT 'submitted' COMMENT '工单状态',
  `priority` enum('low','normal','high','urgent') COLLATE utf8mb4_unicode_ci DEFAULT 'normal' COMMENT '优先级',
  `assignee_id` int DEFAULT NULL COMMENT '处理人员ID',
  `assigned_at` timestamp NULL DEFAULT NULL COMMENT '派单时间',
  `solution` text COLLATE utf8mb4_unicode_ci COMMENT '解决方案',
  `completed_at` timestamp NULL DEFAULT NULL COMMENT '完成时间',
  `rating` int DEFAULT NULL COMMENT '评分 1-5',
  `review` text COLLATE utf8mb4_unicode_ci COMMENT '评价内容',
  `reviewed_at` timestamp NULL DEFAULT NULL COMMENT '评价时间',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `lat` float DEFAULT NULL,
  `lng` float DEFAULT NULL,
  `formatted_address` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `province` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `city` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `district` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `street` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `street_number` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `poi_name` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `poi_address` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `poi_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `floor` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `accuracy` float DEFAULT NULL,
  `location_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `adcode` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `poi_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `location_remark` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `household_number` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `repair_time` datetime DEFAULT NULL COMMENT '预约维修时间',
  `entrance_info` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '入口信息（如：1号楼东门）',
  `is_maintenance` tinyint(1) DEFAULT '0' COMMENT '是否为物业维修工单',
  PRIMARY KEY (`id`),
  UNIQUE KEY `feedback_no` (`feedback_no`),
  KEY `idx_feedback_no` (`feedback_no`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_assignee_id` (`assignee_id`),
  CONSTRAINT `feedbacks_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `feedbacks_ibfk_2` FOREIGN KEY (`assignee_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=82 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='问题反馈表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feedbacks`
--

LOCK TABLES `feedbacks` WRITE;
/*!40000 ALTER TABLE `feedbacks` DISABLE KEYS */;
INSERT INTO `feedbacks` VALUES (45,'BX202604157685',15,'suggestion','你好有一些问题','你好有一些问题',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138001',NULL,'completed','normal',24,'2026-04-15 01:21:55','ok','2026-04-15 02:42:49',NULL,NULL,'2026-04-15 02:43:21','2026-04-15 00:55:42','2026-04-15 02:43:20',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(46,'BX202604153136',20,'other','你好','你好',NULL,NULL,NULL,NULL,NULL,NULL,0,NULL,'13526549862',NULL,'completed','normal',24,'2026-04-16 09:06:27','sdad','2026-04-16 09:10:36',NULL,NULL,'2026-04-16 09:11:25','2026-04-15 02:06:51','2026-04-16 09:11:25',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,0),(47,'BX202604150938',20,'sanitation','在哪个地方出现了什么问题','在哪个地方出现了什么问题',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13526549862',NULL,'completed','normal',24,'2026-04-16 09:06:29','12','2026-04-16 09:10:30',NULL,NULL,'2026-04-16 09:11:21','2026-04-15 02:07:40','2026-04-16 09:11:20',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0),(48,'BX202604158452',26,'sanitation','有问题','有问题',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138008',NULL,'completed','normal',24,'2026-04-16 09:06:30','asdfdsfdsfdsfdsf','2026-04-16 09:10:54',NULL,NULL,'2026-04-16 09:11:17','2026-04-15 11:26:30','2026-04-16 09:11:17',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(49,'BX202604158986',20,'other','1','1',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138012',NULL,'completed','normal',24,'2026-04-15 12:31:26','1','2026-04-15 12:31:46',NULL,NULL,'2026-04-16 01:51:10','2026-04-15 11:33:55','2026-04-16 01:51:09',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0),(50,'BX202604167478',15,'repair','123','123',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138001',NULL,'completed','normal',24,'2026-04-16 09:06:32','2323123','2026-04-16 09:10:48',NULL,NULL,'2026-04-16 09:11:14','2026-04-16 01:49:03','2026-04-16 09:11:14',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1','2026-04-16 09:48:00','east',1),(51,'BX202604168942',20,'repair','问题较多','问题较多',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138002',NULL,'completed','normal',24,'2026-04-16 09:06:34','1','2026-04-16 09:10:22',NULL,NULL,'2026-04-16 09:11:13','2026-04-16 01:59:19','2026-04-16 09:11:13',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1','2026-04-16 09:59:00','east',1),(52,'BX202604167763',15,'other','123','123',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138001',NULL,'completed','normal',24,'2026-04-17 07:21:39','2','2026-04-17 09:31:46',NULL,NULL,'2026-04-20 05:10:41','2026-04-16 07:24:29','2026-04-20 05:10:40',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(53,'BX202604161215',15,'other','324','324',NULL,NULL,NULL,NULL,NULL,'23',0,NULL,'13800138001',NULL,'completed','normal',24,'2026-04-16 07:34:14','ok','2026-04-16 08:37:37',NULL,NULL,'2026-04-16 09:06:20','2026-04-16 07:33:48','2026-04-16 09:06:19',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'23',NULL,NULL,0),(54,'BX202604174205',15,'other','12','12',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138001',NULL,'completed','normal',24,'2026-04-17 07:19:45','1','2026-04-17 09:31:42',NULL,NULL,'2026-04-20 05:10:42','2026-04-17 02:48:17','2026-04-20 05:10:42',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(55,'BX202604173586',20,'sanitation','12','12',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138002',NULL,'completed','normal',24,'2026-04-24 03:53:11','12','2026-04-27 04:30:02',NULL,NULL,'2026-04-28 04:34:41','2026-04-17 09:09:43','2026-04-28 04:34:41',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(56,'BX202604204648',20,'suggestion','修修路灯吧','修修路灯吧',NULL,NULL,NULL,NULL,NULL,'二号路',0,NULL,'13800138002',NULL,'completed','normal',24,'2026-04-24 03:53:08','修修路灯吧','2026-04-27 04:30:07',NULL,NULL,'2026-04-28 04:34:40','2026-04-20 05:00:46','2026-04-28 04:34:39',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'二号路',NULL,NULL,0),(59,'BX202604280079',20,'other','12','12',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138002',NULL,'completed','normal',24,'2026-05-07 08:03:30','fgg','2026-05-08 02:23:45',NULL,NULL,'2026-05-08 02:32:15','2026-04-28 05:03:26','2026-05-08 02:32:15',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(60,'BX202605089869',20,'other','1','1',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138002',NULL,'completed','normal',24,'2026-05-08 05:37:27','123','2026-05-10 08:49:29',NULL,NULL,'2026-05-10 08:50:01','2026-05-08 03:00:30','2026-05-10 08:50:01',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0),(61,'BX202605089800',1,'other','1','1',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138000',NULL,'assigned','normal',24,'2026-05-12 03:56:39',NULL,NULL,NULL,NULL,NULL,'2026-05-08 05:37:03','2026-05-12 11:56:38',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0),(78,'BX202605127539',20,'other','1','1',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138045',NULL,'assigned','normal',34,'2026-05-12 17:28:07',NULL,NULL,NULL,NULL,NULL,'2026-05-12 12:14:02','2026-05-13 01:28:07',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(79,'BX202605123388',20,'other','12','12',NULL,NULL,NULL,NULL,NULL,'12',0,NULL,'13800138045',NULL,'submitted','normal',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-05-12 12:37:54',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'12',NULL,NULL,0),(80,'BX202605133652',20,'other','1','1',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138045',NULL,'submitted','normal',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-05-13 01:44:15',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0),(81,'BX202605133945',20,'other','1','1',NULL,NULL,NULL,NULL,NULL,'1',0,NULL,'13800138045',NULL,'submitted','normal',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2026-05-13 01:53:36',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'1',NULL,NULL,0);
/*!40000 ALTER TABLE `feedbacks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `food_safety_reports`
--

DROP TABLE IF EXISTS `food_safety_reports`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `food_safety_reports` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '报告标题',
  `report_date` datetime NOT NULL COMMENT '检测日期',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '检测状态：合格/不合格',
  `items` json DEFAULT NULL COMMENT '检测项目列表',
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_food_safety_reports_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `food_safety_reports`
--

LOCK TABLES `food_safety_reports` WRITE;
/*!40000 ALTER TABLE `food_safety_reports` DISABLE KEYS */;
INSERT INTO `food_safety_reports` VALUES (3,'2026年4月食品安全检测报告','2026-04-15 00:00:00','合格','[{\"name\": \"蔬菜农残检测\", \"result\": \"合格\"}, {\"name\": \"肉类检疫\", \"result\": \"合格\"}, {\"name\": \"食用油检测\", \"result\": \"合格\"}, {\"name\": \"餐具卫生\", \"result\": \"合格\"}]','2026-04-16 14:07:45',NULL),(4,'2026年3月食品安全检测报告','2026-03-18 00:00:00','合格','[{\"name\": \"蔬菜农残检测\", \"result\": \"合格\"}, {\"name\": \"肉类检疫\", \"result\": \"合格\"}, {\"name\": \"食用油检测\", \"result\": \"合格\"}, {\"name\": \"餐具卫生\", \"result\": \"合格\"}]','2026-04-16 14:07:45',NULL);
/*!40000 ALTER TABLE `food_safety_reports` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `food_sample_records`
--

DROP TABLE IF EXISTS `food_sample_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `food_sample_records` (
  `id` int NOT NULL AUTO_INCREMENT,
  `food_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '食品名称',
  `sample_time` datetime NOT NULL COMMENT '留样时间',
  `storage_location` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '存放位置',
  `expiry_time` datetime NOT NULL COMMENT '有效期至',
  `operator` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作人',
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_food_sample_records_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `food_sample_records`
--

LOCK TABLES `food_sample_records` WRITE;
/*!40000 ALTER TABLE `food_sample_records` DISABLE KEYS */;
INSERT INTO `food_sample_records` VALUES (1,'红烧肉','2026-04-16 12:00:00','留样柜A-01','2026-04-18 12:00:00','张厨师','2026-04-16 14:07:45',NULL),(2,'清蒸鱼','2026-04-16 12:00:00','留样柜A-02','2026-04-18 12:00:00','李厨师','2026-04-16 14:07:45',NULL),(3,'清炒时蔬','2026-04-16 12:00:00','留样柜A-03','2026-04-18 12:00:00','王厨师','2026-04-16 14:07:45',NULL);
/*!40000 ALTER TABLE `food_sample_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `food_trace_records`
--

DROP TABLE IF EXISTS `food_trace_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `food_trace_records` (
  `id` int NOT NULL AUTO_INCREMENT,
  `food_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '食材名称',
  `origin` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '产地',
  `supplier` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '供应商',
  `batch` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '批次号',
  `arrival_date` datetime NOT NULL COMMENT '到货日期',
  `certificate` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '证书状态',
  `certificate_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '证书文件URL',
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_food_trace_records_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `food_trace_records`
--

LOCK TABLES `food_trace_records` WRITE;
/*!40000 ALTER TABLE `food_trace_records` DISABLE KEYS */;
INSERT INTO `food_trace_records` VALUES (1,'五花肉','山东寿光','鑫农源食品有限公司','20260415001','2026-04-15 00:00:00','已上传',NULL,'2026-04-16 14:07:45',NULL),(2,'西兰花','云南昆明','绿源蔬菜基地','20260416002','2026-04-16 00:00:00','已上传',NULL,'2026-04-16 14:07:45',NULL),(3,'草鱼','湖北洪湖','洪湖水产养殖基地','20260416003','2026-04-16 00:00:00','已上传',NULL,'2026-04-16 14:07:45',NULL);
/*!40000 ALTER TABLE `food_trace_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory`
--

DROP TABLE IF EXISTS `inventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stock` int NOT NULL,
  `unit` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warning_threshold` int NOT NULL,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_inventory_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory`
--

LOCK TABLES `inventory` WRITE;
/*!40000 ALTER TABLE `inventory` DISABLE KEYS */;
/*!40000 ALTER TABLE `inventory` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '接收用户ID',
  `type` enum('feedback_update','appointment','order_status','system_notice') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '通知类型',
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '通知标题',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '通知内容',
  `business_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '业务类型',
  `business_id` int DEFAULT NULL COMMENT '业务ID',
  `extra_data` json DEFAULT NULL COMMENT '扩展数据',
  `template_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '微信模板ID',
  `wechat_message_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '微信消息ID',
  `wechat_sent` tinyint(1) DEFAULT '0' COMMENT '是否已发送微信通知',
  `wechat_sent_at` timestamp NULL DEFAULT NULL COMMENT '微信通知发送时间',
  `status` enum('unread','read','deleted') COLLATE utf8mb4_unicode_ci DEFAULT 'unread' COMMENT '通知状态',
  `read_at` timestamp NULL DEFAULT NULL COMMENT '阅读时间',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_type` (`type`),
  KEY `idx_status` (`status`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=374 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (31,15,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已完成','reservation',15,'{\"status\": \"completed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-07\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 07:44:37'),(32,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',18,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-07\", \"reservation_time\": \"10:30\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 07:44:38'),(33,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',17,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-07\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 07:44:39'),(34,15,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已完成','reservation',16,'{\"status\": \"completed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-07\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 07:44:40'),(35,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',11,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-04\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 07:44:42'),(36,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',19,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"07:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-15 09:13:27'),(37,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',19,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"07:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:35:00'),(38,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已确认','reservation',26,'{\"status\": \"confirmed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:08'),(39,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已完成','reservation',26,'{\"status\": \"completed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:09'),(40,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已确认','reservation',25,'{\"status\": \"confirmed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:10'),(41,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已完成','reservation',25,'{\"status\": \"completed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:10'),(42,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',27,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"08:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:11'),(43,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',27,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"08:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:11'),(44,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',24,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-15\", \"reservation_time\": \"20:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:12'),(45,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',24,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-15\", \"reservation_time\": \"20:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:36:13'),(46,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已确认','reservation',28,'{\"status\": \"confirmed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:41:29'),(47,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已确认','reservation',28,'{\"status\": \"confirmed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:41:32'),(48,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已确认','reservation',28,'{\"status\": \"confirmed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:41:32'),(49,26,'appointment','预约状态更新','您的预约「羽毛球场」状态已更新为：已完成','reservation',28,'{\"status\": \"completed\", \"service_name\": \"羽毛球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:41:36'),(50,26,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已确认','reservation',29,'{\"status\": \"confirmed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:41:52'),(51,26,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已完成','reservation',29,'{\"status\": \"completed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 07:44:22'),(52,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',30,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 08:30:37'),(53,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',30,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-16\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-16 09:09:52'),(54,15,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',31,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-04-17\", \"reservation_time\": \"08:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-17 09:32:29'),(82,1,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(83,15,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(84,18,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(85,19,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'read','2026-05-08 01:14:07','2026-04-28 05:34:23'),(86,20,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(87,24,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(88,25,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(89,26,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(90,27,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(91,32,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-04-28 05:34:23'),(92,33,'system_notice','新公告发布','【消杀】\n杀毒...','announcement',30,'{\"announcement_id\": 30}',NULL,NULL,0,NULL,'unread',NULL,'2026-04-28 05:34:23'),(93,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',35,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"14:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 02:30:39'),(94,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',35,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"14:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 02:30:41'),(95,20,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已确认','reservation',42,'{\"status\": \"confirmed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:46'),(96,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',36,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"15:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:49'),(97,1,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',37,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:51'),(98,20,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已完成','reservation',42,'{\"status\": \"completed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:51'),(99,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',41,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"18:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:52'),(100,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',40,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"19:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:26:52'),(101,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',43,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:30:14'),(102,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',43,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:30:17'),(103,20,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已确认','reservation',44,'{\"status\": \"confirmed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-05-09\", \"reservation_time\": \"12:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:30:44'),(104,20,'appointment','预约状态更新','您的预约「理发店」状态已更新为：已完成','reservation',44,'{\"status\": \"completed\", \"service_name\": \"理发店\", \"reservation_date\": \"2026-05-09\", \"reservation_time\": \"12:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:30:45'),(105,20,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已确认','reservation',46,'{\"status\": \"confirmed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"11:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:29'),(106,20,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已确认','reservation',45,'{\"status\": \"confirmed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"12:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:30'),(107,26,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已确认','reservation',47,'{\"status\": \"confirmed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"13:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:30'),(108,26,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已确认','reservation',48,'{\"status\": \"confirmed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"14:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:31'),(109,20,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已完成','reservation',46,'{\"status\": \"completed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"11:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:31'),(110,20,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已完成','reservation',45,'{\"status\": \"completed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"12:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:32'),(111,26,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已完成','reservation',47,'{\"status\": \"completed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"13:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:32'),(112,26,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已完成','reservation',48,'{\"status\": \"completed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-08\", \"reservation_time\": \"14:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-08 09:31:32'),(113,19,'order_status','新随手拍反馈','【家电维修】12','problem_feedback',46,NULL,NULL,NULL,0,NULL,'read','2026-05-09 17:52:19','2026-05-10 01:50:49'),(114,20,'order_status','新随手拍反馈','【家电维修】12','problem_feedback',46,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 01:50:49'),(115,19,'order_status','新物业维修订单','【电路维修】1','problem_feedback',47,NULL,NULL,NULL,0,NULL,'read','2026-05-09 18:00:04','2026-05-10 01:55:12'),(116,20,'order_status','新物业维修订单','【电路维修】1','problem_feedback',47,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 01:55:12'),(117,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',52,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:26\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 52}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 02:10:26'),(118,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',52,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:26\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 52}',NULL,NULL,0,NULL,'read','2026-05-09 18:11:08','2026-05-10 02:10:26'),(119,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',52,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:26\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 52}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:10:26'),(120,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',53,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:45\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 53}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 02:10:45'),(121,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',53,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:45\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 53}',NULL,NULL,0,NULL,'read','2026-05-09 18:11:08','2026-05-10 02:10:45'),(122,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',53,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:10:45\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 53}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:10:45'),(123,19,'order_status','新物业维修订单','【综合维修】12','problem_feedback',48,NULL,NULL,NULL,0,NULL,'read','2026-05-09 18:11:08','2026-05-10 02:10:57'),(124,20,'order_status','新物业维修订单','【综合维修】12','problem_feedback',48,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:10:57'),(125,32,'order_status','新预约服务','有新的预约：音乐室','reservation',54,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:11:33\", \"service_name\": \"音乐室\", \"contact_phone\": \"13800138045\", \"reservation_id\": 54}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 02:11:33'),(126,19,'order_status','新预约服务','有新的预约：音乐室','reservation',54,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:11:33\", \"service_name\": \"音乐室\", \"contact_phone\": \"13800138045\", \"reservation_id\": 54}',NULL,NULL,0,NULL,'read','2026-05-09 18:13:40','2026-05-10 02:11:33'),(127,20,'order_status','新预约服务','有新的预约：音乐室','reservation',54,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:11:33\", \"service_name\": \"音乐室\", \"contact_phone\": \"13800138045\", \"reservation_id\": 54}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:11:33'),(128,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',55,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:14:18\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 55}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 02:14:18'),(129,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',55,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:14:18\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 55}',NULL,NULL,0,NULL,'read','2026-05-09 18:39:29','2026-05-10 02:14:18'),(130,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',55,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:14:18\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 55}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:14:18'),(131,19,'order_status','新物业维修订单','【水管维修】12','problem_feedback',49,NULL,NULL,NULL,0,NULL,'read','2026-05-09 18:39:29','2026-05-10 02:14:28'),(132,20,'order_status','新物业维修订单','【水管维修】12','problem_feedback',49,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:14:28'),(133,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',56,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:39:35\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 56}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 02:39:35'),(134,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',56,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:39:35\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 56}',NULL,NULL,0,NULL,'read','2026-05-09 18:56:49','2026-05-10 02:39:35'),(135,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',56,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-10 10:39:35\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 56}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:39:35'),(136,19,'order_status','新随手拍反馈','【other】1','feedback',72,NULL,NULL,NULL,0,NULL,'read','2026-05-09 18:59:28','2026-05-10 02:57:03'),(137,20,'order_status','新随手拍反馈','【other】1','feedback',72,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 02:57:03'),(138,1,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:54'),(139,15,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:54'),(140,18,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:54'),(141,19,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 03:03:55'),(142,20,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(143,24,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(144,25,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(145,26,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(146,27,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(147,32,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 03:03:55'),(148,33,'system_notice','新公告发布','【停水】\n8-10...','announcement',29,'{\"announcement_id\": 29}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(149,1,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(150,15,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(151,18,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(152,19,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 03:03:55'),(153,20,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(154,24,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(155,25,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(156,26,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(157,27,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(158,32,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 03:03:55'),(159,33,'system_notice','新公告发布','【停电】\n7-12...','announcement',28,'{\"announcement_id\": 28}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:03:55'),(160,1,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(161,15,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(162,18,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(163,19,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 03:04:00'),(164,20,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(165,24,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(166,25,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(167,26,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(168,27,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(169,32,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-10 03:04:00'),(170,33,'system_notice','新公告发布','【1】\n1...','announcement',31,'{\"announcement_id\": 31}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 03:04:00'),(171,33,'order_status','新餐厅订单','有新的餐厅订单：#15','restaurant_order',15,'{\"order_id\": 15, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:04:26\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:04:26'),(172,19,'order_status','新餐厅订单','有新的餐厅订单：#15','restaurant_order',15,'{\"order_id\": 15, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:04:26\"}',NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 06:04:26'),(173,20,'order_status','新餐厅订单','有新的餐厅订单：#15','restaurant_order',15,'{\"order_id\": 15, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:04:26\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:04:26'),(174,33,'order_status','新餐厅订单','有新的餐厅订单：#16','restaurant_order',16,'{\"order_id\": 16, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:10:45\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:10:45'),(175,19,'order_status','新餐厅订单','有新的餐厅订单：#16','restaurant_order',16,'{\"order_id\": 16, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:10:45\"}',NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 06:10:45'),(176,20,'order_status','新餐厅订单','有新的餐厅订单：#16','restaurant_order',16,'{\"order_id\": 16, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:10:45\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:10:45'),(177,33,'order_status','新餐厅订单','有新的餐厅订单：#17','restaurant_order',17,'{\"order_id\": 17, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:22\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:17:22'),(178,19,'order_status','新餐厅订单','有新的餐厅订单：#17','restaurant_order',17,'{\"order_id\": 17, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:22\"}',NULL,NULL,0,NULL,'read','2026-05-10 17:10:23','2026-05-10 06:17:22'),(179,20,'order_status','新餐厅订单','有新的餐厅订单：#17','restaurant_order',17,'{\"order_id\": 17, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:22\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:17:22'),(180,33,'order_status','新餐厅订单','有新的餐厅订单：#18','restaurant_order',18,'{\"order_id\": 18, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:59\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:17:59'),(181,19,'order_status','新餐厅订单','有新的餐厅订单：#18','restaurant_order',18,'{\"order_id\": 18, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:59\"}',NULL,NULL,0,NULL,'read','2026-05-10 17:10:23','2026-05-10 06:17:59'),(182,20,'order_status','新餐厅订单','有新的餐厅订单：#18','restaurant_order',18,'{\"order_id\": 18, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:17:59\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:17:59'),(183,33,'order_status','新餐厅订单','有新的餐厅订单：#19','restaurant_order',19,'{\"order_id\": 19, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:52:14\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:52:14'),(184,19,'order_status','新餐厅订单','有新的餐厅订单：#19','restaurant_order',19,'{\"order_id\": 19, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:52:14\"}',NULL,NULL,0,NULL,'read','2026-05-10 17:10:21','2026-05-10 06:52:14'),(185,20,'order_status','新餐厅订单','有新的餐厅订单：#19','restaurant_order',19,'{\"order_id\": 19, \"user_name\": \"123\", \"created_at\": \"2026-05-10 14:52:14\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 06:52:14'),(186,19,'order_status','新物业维修订单','【家电维修】存在问题','problem_feedback',50,NULL,NULL,NULL,0,NULL,'read','2026-05-10 17:10:20','2026-05-10 07:28:06'),(187,20,'order_status','新物业维修订单','【家电维修】存在问题','problem_feedback',50,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 07:28:06'),(188,19,'order_status','新物业维修订单','【水管维修】1','problem_feedback',51,NULL,NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 07:51:59'),(189,20,'order_status','新物业维修订单','【水管维修】1','problem_feedback',51,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 07:51:59'),(190,19,'order_status','新物业维修订单','【综合维修】1','problem_feedback',52,NULL,NULL,NULL,0,NULL,'read','2026-05-10 17:24:57','2026-05-10 07:57:29'),(191,20,'order_status','新物业维修订单','【综合维修】1','problem_feedback',52,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 07:57:29'),(192,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',52,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-10\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 08:31:24'),(193,20,'appointment','预约状态更新','您的预约「音乐室」状态已更新为：已完成','reservation',54,'{\"status\": \"completed\", \"service_name\": \"音乐室\", \"reservation_date\": \"2026-05-10\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 08:31:25'),(194,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',53,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-10\", \"reservation_time\": \"11:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 08:31:25'),(195,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',55,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-10\", \"reservation_time\": \"13:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 08:31:25'),(196,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',56,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-10\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-10 08:31:26'),(197,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',57,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:44:08\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 57}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-11 01:44:08'),(198,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',57,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:44:08\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 57}',NULL,NULL,0,NULL,'read','2026-05-10 19:14:00','2026-05-11 01:44:08'),(199,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',57,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:44:08\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 57}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:44:08'),(200,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',57,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-11\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:44:16'),(201,26,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',57,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-11\", \"reservation_time\": \"09:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:44:17'),(202,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',58,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:56:57\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 58}',NULL,NULL,0,NULL,'read','2026-05-10 17:57:58','2026-05-11 01:56:57'),(203,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',58,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:56:57\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 58}',NULL,NULL,0,NULL,'read','2026-05-10 19:14:00','2026-05-11 01:56:57'),(204,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',58,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-11 09:56:57\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138008\", \"reservation_id\": 58}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:56:57'),(205,19,'order_status','新物业维修订单','【电路维修】11','problem_feedback',53,NULL,NULL,NULL,0,NULL,'read','2026-05-10 19:14:00','2026-05-11 01:57:48'),(206,20,'order_status','新物业维修订单','【电路维修】11','problem_feedback',53,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:57:48'),(207,19,'order_status','新随手拍反馈','【other】1','feedback',73,NULL,NULL,NULL,0,NULL,'read','2026-05-10 19:14:00','2026-05-11 01:58:19'),(208,20,'order_status','新随手拍反馈','【other】1','feedback',73,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 01:58:19'),(209,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',59,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:18:52\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 59}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:18:52'),(210,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',59,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:18:52\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 59}',NULL,NULL,0,NULL,'read','2026-05-10 18:20:08','2026-05-11 02:18:52'),(211,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',59,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:18:52\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 59}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:18:52'),(212,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',60,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:19:13\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 60}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:19:13'),(213,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',60,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:19:13\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 60}',NULL,NULL,0,NULL,'read','2026-05-10 18:20:07','2026-05-11 02:19:13'),(214,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',60,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 10:19:13\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 60}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:19:13'),(215,19,'order_status','新物业维修订单','【综合维修】1','problem_feedback',54,NULL,NULL,NULL,0,NULL,'read','2026-05-10 18:20:07','2026-05-11 02:19:23'),(216,20,'order_status','新物业维修订单','【综合维修】1','problem_feedback',54,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:19:23'),(217,19,'order_status','新随手拍反馈','【suggestion】12','feedback',74,NULL,NULL,NULL,0,NULL,'read','2026-05-10 18:20:07','2026-05-11 02:19:29'),(218,20,'order_status','新随手拍反馈','【suggestion】12','feedback',74,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:19:29'),(219,19,'order_status','新物业维修订单','【家电维修】1','problem_feedback',55,NULL,NULL,NULL,0,NULL,'read','2026-05-10 19:14:00','2026-05-11 02:20:15'),(220,20,'order_status','新物业维修订单','【家电维修】1','problem_feedback',55,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 02:20:15'),(221,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',61,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 14:59:20\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 61}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 06:59:20'),(222,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',61,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 14:59:20\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 61}',NULL,NULL,0,NULL,'read','2026-05-10 22:59:27','2026-05-11 06:59:20'),(223,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',61,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 14:59:20\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 61}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 06:59:20'),(224,19,'order_status','新物业维修订单','【综合维修】12','problem_feedback',56,NULL,NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-11 06:59:44'),(225,20,'order_status','新物业维修订单','【综合维修】12','problem_feedback',56,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 06:59:44'),(226,19,'order_status','新随手拍反馈','【suggestion】1','feedback',75,NULL,NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-11 06:59:55'),(227,20,'order_status','新随手拍反馈','【suggestion】1','feedback',75,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 06:59:55'),(228,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',62,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:00:30\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 62}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 07:00:30'),(229,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',62,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:00:30\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 62}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-11 07:00:30'),(230,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',62,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:00:30\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 62}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 07:00:30'),(231,32,'order_status','新预约服务','有新的预约：理发店','reservation',63,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:14:55\", \"service_name\": \"理发店\", \"contact_phone\": \"13800138045\", \"reservation_id\": 63}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 07:14:55'),(232,19,'order_status','新预约服务','有新的预约：理发店','reservation',63,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:14:55\", \"service_name\": \"理发店\", \"contact_phone\": \"13800138045\", \"reservation_id\": 63}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-11 07:14:55'),(233,20,'order_status','新预约服务','有新的预约：理发店','reservation',63,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-11 15:14:55\", \"service_name\": \"理发店\", \"contact_phone\": \"13800138045\", \"reservation_id\": 63}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-11 07:14:55'),(234,1,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(235,15,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(236,18,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(237,19,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-12 03:29:12'),(238,20,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(239,24,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(240,25,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(241,26,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(242,27,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(243,32,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(244,33,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(245,34,'system_notice','新公告发布','【停水公告】\n下午...','announcement',32,'{\"announcement_id\": 32}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:29:12'),(246,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',64,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:21\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 64}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:21'),(247,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',64,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:21\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 64}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-12 03:45:21'),(248,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',64,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:21\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 64}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:21'),(249,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',65,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 65}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:32'),(250,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',65,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 65}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-12 03:45:32'),(251,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',65,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 65}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:32'),(252,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',66,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 66}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:32'),(253,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',66,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 66}',NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-12 03:45:32'),(254,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',66,'{\"user_name\": \"www\", \"created_at\": \"2026-05-12 11:45:32\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138011\", \"reservation_id\": 66}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:45:32'),(255,19,'order_status','新随手拍反馈','【suggestion】路边添加一个水龙头','feedback',76,NULL,NULL,NULL,0,NULL,'read','2026-05-11 19:56:07','2026-05-12 03:46:28'),(256,20,'order_status','新随手拍反馈','【suggestion】路边添加一个水龙头','feedback',76,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:46:28'),(257,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',67,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:43\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 67}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:43'),(258,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',67,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:43\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 67}',NULL,NULL,0,NULL,'read','2026-05-11 20:12:09','2026-05-12 03:48:43'),(259,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',67,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:43\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 67}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:43'),(260,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',68,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 68}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:53'),(261,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',68,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 68}',NULL,NULL,0,NULL,'read','2026-05-11 20:12:08','2026-05-12 03:48:53'),(262,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',68,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 68}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:53'),(263,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',69,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 69}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:53'),(264,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',69,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 69}',NULL,NULL,0,NULL,'read','2026-05-11 20:12:07','2026-05-12 03:48:53'),(265,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',69,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:48:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 69}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:48:53'),(266,32,'order_status','新预约服务','有新的预约：羽毛球场','reservation',70,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 70}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:33'),(267,19,'order_status','新预约服务','有新的预约：羽毛球场','reservation',70,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 70}',NULL,NULL,0,NULL,'read','2026-05-11 20:12:07','2026-05-12 03:49:33'),(268,20,'order_status','新预约服务','有新的预约：羽毛球场','reservation',70,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 70}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:33'),(269,32,'order_status','新预约服务','有新的预约：羽毛球场','reservation',71,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 71}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:43'),(270,19,'order_status','新预约服务','有新的预约：羽毛球场','reservation',71,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 71}',NULL,NULL,0,NULL,'read','2026-05-11 20:12:07','2026-05-12 03:49:43'),(271,20,'order_status','新预约服务','有新的预约：羽毛球场','reservation',71,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 71}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:43'),(272,32,'order_status','新预约服务','有新的预约：羽毛球场','reservation',72,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 72}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:43'),(273,19,'order_status','新预约服务','有新的预约：羽毛球场','reservation',72,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 72}',NULL,NULL,0,NULL,'read','2026-05-11 20:11:57','2026-05-12 03:49:43'),(274,20,'order_status','新预约服务','有新的预约：羽毛球场','reservation',72,'{\"user_name\": \"abc\", \"created_at\": \"2026-05-12 11:49:43\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138009\", \"reservation_id\": 72}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:43'),(275,19,'order_status','新物业维修订单','【水管维修】水管破裂','problem_feedback',57,NULL,NULL,NULL,0,NULL,'read','2026-05-11 20:11:55','2026-05-12 03:49:56'),(276,20,'order_status','新物业维修订单','【水管维修】水管破裂','problem_feedback',57,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:49:56'),(277,19,'order_status','新随手拍反馈','【suggestion】修一个水管','feedback',77,NULL,NULL,NULL,0,NULL,'read','2026-05-11 20:11:49','2026-05-12 03:50:16'),(278,20,'order_status','新随手拍反馈','【suggestion】修一个水管','feedback',77,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 03:50:16'),(279,1,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(280,15,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(281,18,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(282,19,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 04:09:37'),(283,20,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(284,24,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(285,25,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(286,26,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(287,27,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(288,32,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(289,33,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(290,34,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(291,35,'system_notice','新公告发布','【阿萨】\n阿萨...','announcement',33,'{\"announcement_id\": 33}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:09:37'),(292,1,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(293,15,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(294,18,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(295,19,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 04:12:20'),(296,20,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(297,24,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(298,25,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(299,26,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(300,27,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(301,32,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(302,33,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(303,34,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(304,35,'system_notice','新公告发布','【11】\n11...','announcement',34,'{\"announcement_id\": 34}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 04:12:20'),(305,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',73,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:09\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 73}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 08:13:09'),(306,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',73,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:09\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 73}',NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 08:13:09'),(307,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',73,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:09\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 73}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 08:13:09'),(308,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',74,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 74}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 08:13:15'),(309,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',74,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 74}',NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 08:13:15'),(310,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',74,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 16:13:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 74}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 08:13:15'),(311,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',75,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:07:37\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 75}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:07:37'),(312,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',75,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:07:37\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 75}',NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 12:07:37'),(313,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',75,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:07:37\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 75}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:07:37'),(314,19,'order_status','新随手拍反馈','【other】1','feedback',78,NULL,NULL,NULL,0,NULL,'read','2026-05-12 04:37:30','2026-05-12 12:14:02'),(315,20,'order_status','新随手拍反馈','【other】1','feedback',78,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:14:02'),(316,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',76,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:37:41\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 76}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:37:41'),(317,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',76,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:37:41\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 76}',NULL,NULL,0,NULL,'read','2026-05-12 04:38:23','2026-05-12 12:37:41'),(318,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',76,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:37:41\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 76}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:37:41'),(319,19,'order_status','新随手拍反馈','【other】12','feedback',79,NULL,NULL,NULL,0,NULL,'read','2026-05-12 04:38:23','2026-05-12 12:37:54'),(320,20,'order_status','新随手拍反馈','【other】12','feedback',79,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:37:54'),(321,19,'order_status','新物业维修订单','【电路维修】1','problem_feedback',58,NULL,NULL,NULL,0,NULL,'read','2026-05-12 04:38:23','2026-05-12 12:38:02'),(322,20,'order_status','新物业维修订单','【电路维修】1','problem_feedback',58,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:38:02'),(323,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',77,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:41:29\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 77}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:41:29'),(324,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',77,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:41:29\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 77}',NULL,NULL,0,NULL,'read','2026-05-12 04:41:37','2026-05-12 12:41:29'),(325,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',77,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:41:29\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 77}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:41:29'),(326,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',78,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:42:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 78}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:42:53'),(327,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',78,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:42:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 78}',NULL,NULL,0,NULL,'read','2026-05-12 17:30:57','2026-05-12 12:42:53'),(328,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',78,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:42:53\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 78}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:42:53'),(329,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',79,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:45:24\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 79}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:45:24'),(330,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',79,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:45:24\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 79}',NULL,NULL,0,NULL,'read','2026-05-12 17:30:56','2026-05-12 12:45:24'),(331,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',79,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-12 20:45:24\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 79}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-12 12:45:24'),(332,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',80,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:28:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 80}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:28:15'),(333,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',80,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:28:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 80}',NULL,NULL,0,NULL,'read','2026-05-12 17:30:56','2026-05-13 01:28:15'),(334,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',80,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:28:15\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 80}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:28:15'),(335,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',81,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:31:11\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 81}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:31:11'),(336,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',81,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:31:11\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 81}',NULL,NULL,0,NULL,'read','2026-05-12 17:32:46','2026-05-13 01:31:11'),(337,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',81,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:31:11\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 81}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:31:11'),(338,19,'order_status','新物业维修订单','【综合维修】1','problem_feedback',59,NULL,NULL,NULL,0,NULL,'read','2026-05-12 17:32:18','2026-05-13 01:31:39'),(339,20,'order_status','新物业维修订单','【综合维修】1','problem_feedback',59,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:31:39'),(340,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',82,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:32:56\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 82}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:32:56'),(341,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',82,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:32:56\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 82}',NULL,NULL,0,NULL,'read','2026-05-12 17:35:01','2026-05-13 01:32:56'),(342,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',82,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:32:56\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 82}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:32:56'),(343,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',83,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:36:17\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 83}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:36:17'),(344,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',83,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:36:17\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 83}',NULL,NULL,0,NULL,'read','2026-05-12 17:43:20','2026-05-13 01:36:17'),(345,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',83,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:36:17\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 83}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:36:17'),(346,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',84,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:44:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 84}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:44:03'),(347,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',84,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:44:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 84}',NULL,NULL,0,NULL,'read','2026-05-12 17:53:16','2026-05-13 01:44:03'),(348,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',84,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:44:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 84}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:44:03'),(349,19,'order_status','新物业维修订单','【综合维修】12','problem_feedback',60,NULL,NULL,NULL,0,NULL,'read','2026-05-12 17:53:16','2026-05-13 01:44:10'),(350,20,'order_status','新物业维修订单','【综合维修】12','problem_feedback',60,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:44:10'),(351,19,'order_status','新随手拍反馈','【other】1','feedback',80,NULL,NULL,NULL,0,NULL,'read','2026-05-12 17:53:16','2026-05-13 01:44:15'),(352,20,'order_status','新随手拍反馈','【other】1','feedback',80,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:44:15'),(353,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',85,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 85}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:49:03'),(354,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',85,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 85}',NULL,NULL,0,NULL,'read','2026-05-12 17:53:16','2026-05-13 01:49:03'),(355,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',85,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:03\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 85}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:49:03'),(356,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',86,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:36\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 86}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:49:36'),(357,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',86,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:36\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 86}',NULL,NULL,0,NULL,'read','2026-05-12 17:53:16','2026-05-13 01:49:36'),(358,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',86,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:49:36\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 86}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:49:36'),(359,32,'order_status','新预约服务','有新的预约：乒乓球场','reservation',87,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:53:01\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 87}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:01'),(360,19,'order_status','新预约服务','有新的预约：乒乓球场','reservation',87,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:53:01\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 87}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:01'),(361,20,'order_status','新预约服务','有新的预约：乒乓球场','reservation',87,'{\"user_name\": \"科长1\", \"created_at\": \"2026-05-13 09:53:01\", \"service_name\": \"乒乓球场\", \"contact_phone\": \"13800138045\", \"reservation_id\": 87}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:01'),(362,19,'order_status','新物业维修订单','【综合维修】1','problem_feedback',61,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:26'),(363,20,'order_status','新物业维修订单','【综合维修】1','problem_feedback',61,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:26'),(364,19,'order_status','新随手拍反馈','【other】1','feedback',81,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:36'),(365,20,'order_status','新随手拍反馈','【other】1','feedback',81,NULL,NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 01:53:36'),(366,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',83,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-13\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:04'),(367,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已确认','reservation',87,'{\"status\": \"confirmed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-13\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:05'),(368,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',87,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-13\", \"reservation_time\": \"16:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:05'),(369,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',77,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-12\", \"reservation_time\": \"10:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:14'),(370,20,'appointment','预约状态更新','您的预约「乒乓球场」状态已更新为：已完成','reservation',76,'{\"status\": \"completed\", \"service_name\": \"乒乓球场\", \"reservation_date\": \"2026-05-12\", \"reservation_time\": \"12:00\"}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:15'),(371,32,'order_status','新预约服务','有新的预约：羽毛球场','reservation',88,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-13 10:19:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138014\", \"reservation_id\": 88}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:33'),(372,19,'order_status','新预约服务','有新的预约：羽毛球场','reservation',88,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-13 10:19:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138014\", \"reservation_id\": 88}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:33'),(373,20,'order_status','新预约服务','有新的预约：羽毛球场','reservation',88,'{\"user_name\": \"用户\", \"created_at\": \"2026-05-13 10:19:33\", \"service_name\": \"羽毛球场\", \"contact_phone\": \"13800138014\", \"reservation_id\": 88}',NULL,NULL,0,NULL,'unread',NULL,'2026-05-13 02:19:33');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `dish_id` int NOT NULL,
  `quantity` int NOT NULL,
  `price` float NOT NULL,
  `specification` json DEFAULT NULL,
  `created_at` datetime DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `order_id` (`order_id`),
  KEY `dish_id` (`dish_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `restaurant_orders` (`id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`dish_id`) REFERENCES `dishes` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `port_switch_logs`
--

DROP TABLE IF EXISTS `port_switch_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `port_switch_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL COMMENT '用户ID',
  `user_name` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '用户名',
  `user_role` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '用户角色',
  `source_port` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '源端口',
  `target_port` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '目标端口',
  `success` tinyint(1) DEFAULT NULL COMMENT '是否成功',
  `error_message` text COLLATE utf8mb4_unicode_ci COMMENT '错误信息',
  `device_info` json DEFAULT NULL COMMENT '设备信息',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `ix_port_switch_logs_id` (`id`),
  KEY `ix_port_switch_logs_user_id` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=226 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `port_switch_logs`
--

LOCK TABLES `port_switch_logs` WRITE;
/*!40000 ALTER TABLE `port_switch_logs` DISABLE KEYS */;
INSERT INTO `port_switch_logs` VALUES (1,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:11:40'),(2,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:23:00'),(3,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:23:09'),(4,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:23:12'),(5,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:25:08'),(6,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:25:32'),(7,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:28:31'),(8,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-04-16 16:30:36'),(9,24,'维修','staff_maintenance','normal','maintenance',1,NULL,NULL,'2026-04-16 16:37:44'),(10,20,'管理员','admin','normal','manager',1,NULL,NULL,'2026-04-16 17:06:47'),(11,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-16 17:09:32'),(12,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-17 10:48:45'),(13,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-17 10:50:23'),(14,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-17 10:52:40'),(15,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-17 10:56:50'),(16,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-17 11:04:49'),(17,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-17 11:05:17'),(18,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-17 12:17:16'),(19,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-17 15:44:11'),(20,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-20 12:10:34'),(21,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:13:57'),(22,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:15:55'),(23,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:17:59'),(24,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-20 12:18:07'),(25,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:18:27'),(26,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:22:16'),(27,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-20 12:22:19'),(28,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:22:27'),(29,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:25:59'),(30,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:27:50'),(31,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-20 12:27:55'),(32,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:28:12'),(33,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:57:26'),(34,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-20 12:57:30'),(35,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 12:57:51'),(36,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-20 13:00:08'),(37,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-20 13:00:50'),(38,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-21 13:38:16'),(39,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-21 16:30:54'),(40,25,'餐厅','staff_restaurant','normal','restaurant',1,NULL,NULL,'2026-04-21 16:42:18'),(41,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-21 16:50:20'),(42,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-22 10:16:34'),(43,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-22 10:19:11'),(44,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-22 10:19:20'),(45,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-22 10:19:29'),(46,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-22 10:21:26'),(47,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-22 10:21:30'),(48,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-22 10:21:56'),(49,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-22 10:22:01'),(50,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-22 12:25:57'),(51,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-22 12:32:33'),(52,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-24 11:53:13'),(53,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-27 12:29:01'),(54,24,'维修','staff_maintenance','normal','maintenance',1,NULL,NULL,'2026-04-27 12:30:19'),(55,25,'餐厅','staff_restaurant','normal','restaurant',1,NULL,NULL,'2026-04-27 12:31:02'),(56,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-28 12:34:53'),(57,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-28 13:03:11'),(58,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-04-28 13:32:24'),(59,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-28 13:32:33'),(60,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-28 13:32:49'),(61,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-28 13:34:13'),(62,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-04-28 13:34:19'),(63,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-04-28 13:34:32'),(64,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-05-06 15:19:19'),(65,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 15:53:15'),(66,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 16:03:32'),(67,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 16:07:58'),(68,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 16:12:46'),(69,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 16:22:33'),(70,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 16:29:42'),(71,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-07 21:32:20'),(72,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 09:00:05'),(73,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 09:06:59'),(74,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 09:25:51'),(75,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 09:28:26'),(76,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 09:29:59'),(77,20,'管理员','director','manager','normal',1,NULL,NULL,'2026-05-08 10:06:22'),(78,20,'管理员','director','normal','manager',1,NULL,NULL,'2026-05-08 10:15:43'),(79,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-05-08 10:30:34'),(80,20,'管理员','admin','manager','normal',1,NULL,NULL,'2026-05-08 10:32:55'),(81,20,'科长','director','normal','manager',1,NULL,NULL,'2026-05-08 10:32:57'),(82,20,'科长','director','manager','normal',1,NULL,NULL,'2026-05-08 10:59:54'),(83,20,'科长','director','normal','manager',1,NULL,NULL,'2026-05-08 11:00:34'),(84,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 12:52:58'),(85,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 12:57:07'),(86,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:01:33'),(87,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:01:58'),(88,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:06:09'),(89,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 13:07:34'),(90,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 13:07:50'),(91,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:07:55'),(92,20,'科长1','director','normal','normal',1,NULL,NULL,'2026-05-08 13:08:34'),(93,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 13:09:09'),(94,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:10:59'),(95,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 13:11:16'),(96,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 13:11:18'),(97,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 13:37:29'),(98,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 13:37:41'),(99,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 14:53:54'),(100,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 15:08:12'),(101,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 15:15:54'),(102,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 15:21:05'),(103,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 15:25:04'),(104,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 15:41:35'),(105,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 15:49:14'),(106,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 15:49:30'),(107,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 16:53:41'),(108,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 17:01:19'),(109,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 17:03:17'),(110,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 17:03:19'),(111,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 17:19:16'),(112,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 17:26:02'),(113,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-05-08 17:30:38'),(114,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 17:33:03'),(115,20,'科长1','director','normal','manager',1,NULL,NULL,'2026-05-08 17:35:51'),(116,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 17:35:56'),(117,20,'科长1','director','manager','normal',1,NULL,NULL,'2026-05-08 17:40:19'),(118,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-08 17:44:02'),(119,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-08 17:45:42'),(120,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-08 17:49:16'),(121,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 18:06:54'),(122,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-08 18:10:39'),(123,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 09:50:39'),(124,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 09:54:28'),(125,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 10:00:28'),(126,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 10:10:07'),(127,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 10:13:56'),(128,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 10:39:14'),(129,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 10:56:55'),(130,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:04:06'),(131,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:08:50'),(132,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:13:28'),(133,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:16:05'),(134,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:18:43'),(135,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:22:13'),(136,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:24:38'),(137,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:28:50'),(138,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 11:31:03'),(139,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:32:26'),(140,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:32:47'),(141,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:34:39'),(142,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:37:35'),(143,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:40:35'),(144,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:43:19'),(145,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:45:06'),(146,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:46:34'),(147,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 11:48:03'),(148,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-10 11:48:09'),(149,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 14:04:10'),(150,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 14:10:26'),(151,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 14:11:24'),(152,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:12:40'),(153,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:17:09'),(154,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:26:49'),(155,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:34:16'),(156,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:43:08'),(157,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 14:51:58'),(158,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 15:05:18'),(159,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 15:08:25'),(160,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 15:12:05'),(161,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-10 15:15:21'),(162,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:16:44'),(163,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:21:37'),(164,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:27:34'),(165,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:51:46'),(166,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:53:54'),(167,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 15:57:21'),(168,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:01:01'),(169,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:05:44'),(170,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:07:09'),(171,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:12:47'),(172,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:15:37'),(173,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:19:26'),(174,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:19:41'),(175,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:25:10'),(176,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:30:51'),(177,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:50:03'),(178,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-10 16:54:34'),(179,26,'场馆','staff_venue','normal','venue',1,NULL,NULL,'2026-05-11 09:44:13'),(180,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 09:57:29'),(181,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:04:14'),(182,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:09:46'),(183,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:18:22'),(184,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:31:37'),(185,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:32:12'),(186,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:32:37'),(187,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:34:37'),(188,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:35:14'),(189,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:37:12'),(190,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:38:54'),(191,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:42:25'),(192,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 10:46:20'),(193,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-11 14:59:16'),(194,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-11 15:15:06'),(195,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-12 11:29:14'),(196,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 11:36:09'),(197,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-12 12:15:14'),(198,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-12 12:15:44'),(199,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 12:17:11'),(200,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-12 12:18:16'),(201,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 14:36:54'),(202,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-12 14:38:50'),(203,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 14:39:29'),(204,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 14:42:12'),(205,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 14:44:05'),(206,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-12 16:12:09'),(207,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 19:28:14'),(208,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 19:55:21'),(209,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-12 19:56:14'),(210,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:07:32'),(211,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:08:37'),(212,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:13:57'),(213,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:37:38'),(214,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:41:25'),(215,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-12 20:45:20'),(216,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-13 09:28:09'),(217,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-13 09:31:07'),(218,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-13 09:36:13'),(219,20,'科长1','admin','manager','normal',1,NULL,NULL,'2026-05-13 09:43:58'),(220,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-13 09:48:54'),(221,20,'科长1','manager','manager','normal',1,NULL,NULL,'2026-05-13 09:52:57'),(222,20,'科长1','manager','normal','manager',1,NULL,NULL,'2026-05-13 09:55:11'),(223,36,'场馆2','staff_venue','normal','venue',1,NULL,NULL,'2026-05-13 09:56:54'),(224,36,'场馆2','staff_venue','normal','venue',1,NULL,NULL,'2026-05-13 09:57:07'),(225,36,'场馆2','staff_venue','normal','venue',1,NULL,NULL,'2026-05-13 10:19:39');
/*!40000 ALTER TABLE `port_switch_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `price_history`
--

DROP TABLE IF EXISTS `price_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `price_history` (
  `id` int NOT NULL AUTO_INCREMENT,
  `dish_id` int NOT NULL,
  `old_price` float NOT NULL,
  `new_price` float NOT NULL,
  `operator_id` int NOT NULL,
  `created_at` datetime DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `dish_id` (`dish_id`),
  KEY `operator_id` (`operator_id`),
  CONSTRAINT `price_history_ibfk_1` FOREIGN KEY (`dish_id`) REFERENCES `dishes` (`id`),
  CONSTRAINT `price_history_ibfk_2` FOREIGN KEY (`operator_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `price_history`
--

LOCK TABLES `price_history` WRITE;
/*!40000 ALTER TABLE `price_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `price_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `problem_feedback_comments`
--

DROP TABLE IF EXISTS `problem_feedback_comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `problem_feedback_comments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_id` int NOT NULL COMMENT '关联反馈ID',
  `user_id` int NOT NULL COMMENT '评论用户ID',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '评论内容',
  `media_urls` json DEFAULT NULL COMMENT '附件图片URL列表',
  `comment_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '评论类型: user/staff/system',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `feedback_id` (`feedback_id`),
  KEY `user_id` (`user_id`),
  KEY `ix_problem_feedback_comments_id` (`id`),
  CONSTRAINT `problem_feedback_comments_ibfk_1` FOREIGN KEY (`feedback_id`) REFERENCES `problem_feedbacks` (`id`),
  CONSTRAINT `problem_feedback_comments_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `problem_feedback_comments`
--

LOCK TABLES `problem_feedback_comments` WRITE;
/*!40000 ALTER TABLE `problem_feedback_comments` DISABLE KEYS */;
/*!40000 ALTER TABLE `problem_feedback_comments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `problem_feedback_media`
--

DROP TABLE IF EXISTS `problem_feedback_media`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `problem_feedback_media` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_id` int NOT NULL COMMENT '关联反馈ID',
  `media_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '媒体类型: image/video',
  `file_url` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件URL',
  `thumbnail_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '缩略图URL',
  `file_size` int DEFAULT NULL COMMENT '文件大小(字节)',
  `duration` int DEFAULT NULL COMMENT '视频时长(秒)',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `feedback_id` (`feedback_id`),
  KEY `ix_problem_feedback_media_id` (`id`),
  CONSTRAINT `problem_feedback_media_ibfk_1` FOREIGN KEY (`feedback_id`) REFERENCES `problem_feedbacks` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `problem_feedback_media`
--

LOCK TABLES `problem_feedback_media` WRITE;
/*!40000 ALTER TABLE `problem_feedback_media` DISABLE KEYS */;
INSERT INTO `problem_feedback_media` VALUES (3,36,'image','wxfile://temp/OIP-C.webp','wxfile://temp/OIP-C.webp',0,NULL,'2026-04-28 13:03:47');
/*!40000 ALTER TABLE `problem_feedback_media` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `problem_feedbacks`
--

DROP TABLE IF EXISTS `problem_feedbacks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `problem_feedbacks` (
  `id` int NOT NULL AUTO_INCREMENT,
  `feedback_no` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '反馈编号',
  `user_id` int NOT NULL COMMENT '提交用户ID',
  `type` enum('feature','content','experience','water','electricity','internet','gas','appliance','repair','other') COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '问题类型',
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '问题标题',
  `description` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '问题描述',
  `contact_info` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '联系方式',
  `status` enum('pending','processing','resolved','closed','completed') COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '问题状态',
  `priority` enum('low','medium','high') COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '优先级',
  `assignee_id` int DEFAULT NULL COMMENT '处理人员ID',
  `assigned_at` datetime DEFAULT NULL COMMENT '分配时间',
  `solution` text COLLATE utf8mb4_unicode_ci COMMENT '解决方案',
  `completed_at` datetime DEFAULT NULL COMMENT '完成时间',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  `repair_time` datetime DEFAULT NULL COMMENT '预约维修时间',
  `entrance_info` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '入口信息（如：1号楼东门）',
  `is_maintenance` tinyint(1) DEFAULT '0' COMMENT '是否为物业维修工单',
  `room_number` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '房间号',
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_problem_feedbacks_feedback_no` (`feedback_no`),
  KEY `user_id` (`user_id`),
  KEY `assignee_id` (`assignee_id`),
  KEY `ix_problem_feedbacks_id` (`id`),
  CONSTRAINT `problem_feedbacks_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `problem_feedbacks_ibfk_2` FOREIGN KEY (`assignee_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=62 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `problem_feedbacks`
--

LOCK TABLES `problem_feedbacks` WRITE;
/*!40000 ALTER TABLE `problem_feedbacks` DISABLE KEYS */;
INSERT INTO `problem_feedbacks` VALUES (31,'PB202604166441AD',20,'repair','啊啊啊','啊啊啊','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-04-16 02:46:14','2026-04-16 10:07:37','2026-04-16 10:46:13','2026-04-16 10:07:00','east',1,NULL),(32,'PB202604161E7EE0',20,'repair','你好问题比较多','你好问题比较多','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-04-16 02:46:10','2026-04-16 10:12:26','2026-04-16 10:46:10','2026-04-16 10:12:00','west',1,NULL),(33,'PB20260417C210C8',15,'repair','1','1','13800138001 | 13800138001','completed','medium',NULL,NULL,NULL,'2026-04-20 12:45:24','2026-04-17 10:44:09','2026-04-20 20:45:23','2026-04-17 10:44:00','east',1,NULL),(34,'PB20260417AC6248',20,'repair','12','12','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-04-20 12:45:22','2026-04-17 10:48:56','2026-04-20 20:45:22','2026-04-17 10:48:00','west',1,NULL),(35,'PB2026042791ECC8',20,'repair','21','21','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-08 04:31:18','2026-04-27 12:29:28','2026-05-08 12:31:18','2026-04-27 12:29:00','east',1,NULL),(36,'PB2026042862921C',20,'repair','12','12','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-08 04:31:18','2026-04-28 13:03:47','2026-05-08 12:31:18','2026-04-28 13:03:00','west',1,NULL),(37,'PB20260508966418',20,'repair','123','123','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-08 04:31:19','2026-05-08 11:00:20','2026-05-08 12:31:18','2026-05-08 11:00:00','west_gate',1,NULL),(38,'PB20260508FA574A',20,'repair','1','1','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:38','2026-05-08 13:11:29','2026-05-10 10:59:38','2026-05-08 13:11:00','south_gate',1,NULL),(39,'PB202605081CEE08',20,'repair','1','1','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:37','2026-05-08 13:37:34','2026-05-10 10:59:36','2026-05-08 13:37:00','south_gate',1,NULL),(40,'PB20260508AE0531',20,'gas','燃气需要维修','燃气需要维修','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:36','2026-05-08 15:12:33','2026-05-10 10:59:35','2026-05-08 15:12:00','other_entrance',1,NULL),(41,'PB20260508BD8839',20,'electricity','电路有问题','电路有问题','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:36','2026-05-08 15:16:25','2026-05-10 10:59:35','2026-05-08 15:16:00','west_gate',1,NULL),(42,'PB2026050869A629',20,'water','水管破裂','水管破裂','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:35','2026-05-08 15:21:18','2026-05-10 10:59:34','2026-05-08 15:21:00','south_gate',1,NULL),(43,'PB2026050814394F',20,'appliance','有东西损坏','有东西损坏','13800138002 | 13800138002','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:34','2026-05-08 15:25:55','2026-05-10 10:59:34','2026-05-08 15:25:00','south_gate',1,NULL),(44,'PB20260508C55AC7',20,'electricity','1','1','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:34','2026-05-08 17:03:29','2026-05-10 10:59:33','2026-05-08 17:03:00','east_gate',1,NULL),(45,'PB202605083CB38D',20,'electricity','123','123','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:34','2026-05-08 17:07:17','2026-05-10 10:59:33','2026-05-08 17:07:00','east_gate',1,NULL),(46,'PB202605107D2DCD',20,'appliance','12','12','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:33','2026-05-10 09:50:49','2026-05-10 10:59:33','2026-05-10 09:50:00','south_gate',1,NULL),(47,'PB20260510D44E48',20,'electricity','1','1','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:33','2026-05-10 09:55:12','2026-05-10 10:59:32','2026-05-10 09:55:00','west_gate',1,NULL),(48,'PB20260510962DCD',20,'repair','12','12','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:32','2026-05-10 10:10:57','2026-05-10 10:59:32','2026-05-10 10:10:00','south_gate',1,NULL),(49,'PB2026051026F8D9',20,'water','12','12','13800138045 | 13800138045','completed','medium',NULL,NULL,NULL,'2026-05-10 02:59:32','2026-05-10 10:14:28','2026-05-10 10:59:32','2026-05-10 10:14:00','south_gate',1,NULL),(61,'PB20260513349BF9',20,'repair','1','1','13800138045 | 13800138045','pending','medium',NULL,NULL,NULL,NULL,'2026-05-13 09:53:26',NULL,'2026-05-13 09:53:00','east_gate',1,'1');
/*!40000 ALTER TABLE `problem_feedbacks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reservations`
--

DROP TABLE IF EXISTS `reservations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `service_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `reservation_date` date NOT NULL,
  `reservation_time` time NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `user_id` int NOT NULL,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  `user_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户姓名',
  `contact_phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '联系方式',
  `service_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '服务名称',
  `service_duration` float NOT NULL COMMENT '服务时长(小时)',
  `special_request` text COLLATE utf8mb4_unicode_ci COMMENT '特殊需求描述',
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ix_reservations_id` (`id`),
  CONSTRAINT `reservations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=89 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reservations`
--

LOCK TABLES `reservations` WRITE;
/*!40000 ALTER TABLE `reservations` DISABLE KEYS */;
INSERT INTO `reservations` VALUES (19,'pingpong','2026-04-16','07:00:00','completed',26,'2026-04-15 17:12:50','2026-04-16 15:35:00','用户','13800138008','乒乓球场',0.5,''),(20,'pingpong','2026-04-16','08:00:00','cancelled',26,'2026-04-15 17:33:25','2026-04-15 19:09:42','场馆','13800138008','乒乓球场',1,''),(21,'pingpong','2026-04-16','10:00:00','cancelled',26,'2026-04-15 17:33:42','2026-04-15 19:09:46','场馆','13800138008','乒乓球场',1,''),(22,'badminton','2026-04-15','09:00:00','cancelled',26,'2026-04-15 17:48:40','2026-04-15 17:54:52','用户','13800138008','羽毛球场',1,''),(23,'pingpong','2026-04-15','09:00:00','cancelled',26,'2026-04-15 17:54:17','2026-04-15 19:14:02','用户','13800138008','乒乓球场',1,''),(24,'pingpong','2026-04-15','20:00:00','completed',26,'2026-04-15 19:15:24','2026-04-16 15:36:13','用户','13800138008','乒乓球场',1,''),(25,'badminton','2026-04-16','09:00:00','completed',26,'2026-04-15 19:15:33','2026-04-16 15:36:10','用户','13800138008','羽毛球场',1,''),(26,'badminton','2026-04-16','10:00:00','completed',26,'2026-04-15 19:15:33','2026-04-16 15:36:09','用户','13800138008','羽毛球场',1,''),(27,'pingpong','2026-04-16','08:00:00','completed',15,'2026-04-16 15:33:15','2026-04-16 15:36:11','住户1','13800138001','乒乓球场',1,''),(28,'badminton','2026-04-16','16:00:00','completed',26,'2026-04-16 15:41:23','2026-04-16 15:41:36','用户','13800138008','羽毛球场',1,''),(76,'pingpong','2026-05-12','12:00:00','completed',20,'2026-05-12 20:37:41','2026-05-13 10:19:15','科长1','13800138045','乒乓球场',1,''),(77,'pingpong','2026-05-12','10:00:00','completed',20,'2026-05-12 20:41:29','2026-05-13 10:19:14','科长1','13800138045','乒乓球场',1,''),(83,'pingpong','2026-05-13','10:00:00','completed',20,'2026-05-13 09:36:17','2026-05-13 10:19:04','科长1','13800138045','乒乓球场',1,''),(87,'pingpong','2026-05-13','16:00:00','completed',20,'2026-05-13 09:53:01','2026-05-13 10:19:05','科长1','13800138045','乒乓球场',1,''),(88,'badminton','2026-05-13','12:00:00','pending',36,'2026-05-13 10:19:33',NULL,'用户','13800138014','羽毛球场',1,'');
/*!40000 ALTER TABLE `reservations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `restaurant_orders`
--

DROP TABLE IF EXISTS `restaurant_orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `restaurant_orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_no` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `user_id` int NOT NULL,
  `total_price` float NOT NULL,
  `status` enum('PENDING','ACCEPTED','PREPARING','DELIVERING','COMPLETED','CANCELLED') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'PENDING',
  `address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `remark` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  `payment_status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'UNPAID',
  `payment_failed_reason` text COLLATE utf8mb4_unicode_ci,
  `payment_attempts` int NOT NULL DEFAULT '0',
  `last_payment_attempt` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_no` (`order_no`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `restaurant_orders_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `restaurant_orders`
--

LOCK TABLES `restaurant_orders` WRITE;
/*!40000 ALTER TABLE `restaurant_orders` DISABLE KEYS */;
/*!40000 ALTER TABLE `restaurant_orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `rating` int NOT NULL,
  `comment` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_id` (`order_id`),
  KEY `ix_reviews_id` (`id`),
  CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `work_orders` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `roles`
--

DROP TABLE IF EXISTS `roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色名称',
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色代码',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '角色描述',
  `permissions` json NOT NULL COMMENT '权限列表',
  `miniprogram_port` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '小程序端口',
  `is_active` tinyint(1) DEFAULT NULL COMMENT '是否活跃',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `code` (`code`),
  KEY `ix_roles_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `roles`
--

LOCK TABLES `roles` WRITE;
/*!40000 ALTER TABLE `roles` DISABLE KEYS */;
INSERT INTO `roles` VALUES (1,'??','director','????','[\"system_manage\", \"user_manage\", \"role_manage\", \"ticket_view\", \"ticket_assign\", \"ticket_approve\", \"ticket_complete\", \"announcement_manage\", \"statistics_view\"]','http://localhost:3002/manager',1,'2026-03-26 14:53:16',NULL),(8,'test','test','test role','[\"system_manage\"]','http://localhost:3002/manager',1,'2026-03-26 15:02:22',NULL),(10,'总台','reception','前台接待人员，负责访客登记、咨询服务','[\"dashboard_view\", \"ticket_view\", \"ticket_assign\", \"ticket_track\", \"reservation_view\", \"reservation_confirm\", \"reservation_resource\", \"feedback_view\", \"complaint_handle\", \"statistics_ticket\"]',NULL,1,'2026-04-20 13:15:51','2026-04-20 13:34:20'),(11,'后厨','kitchen','后厨工作人员，负责餐饮制作和食品安全','[\"dashboard_view\", \"order_view\", \"order_handle\", \"order_statistics\", \"dish_manage\", \"category_manage\", \"price_adjust\", \"inventory_view\", \"inventory_replenish\", \"purchase_apply\", \"safety_inspection\", \"sample_manage\"]',NULL,1,'2026-04-20 13:15:51','2026-04-20 13:34:20'),(12,'管理员','admin','系统管理员，拥有最高权限','[\"dashboard_view\", \"ticket_view\", \"ticket_assign\", \"ticket_track\", \"reservation_view\", \"reservation_confirm\", \"reservation_resource\", \"feedback_view\", \"complaint_handle\", \"user_manage\", \"role_manage\", \"permission_manage\", \"whitelist_manage\", \"system_settings\", \"announcement_manage\", \"data_backup\", \"statistics_ticket\", \"statistics_user\", \"statistics_operation\", \"log_query\", \"audit_track\", \"order_view\", \"order_handle\", \"order_statistics\", \"dish_manage\", \"category_manage\", \"price_adjust\", \"inventory_view\", \"inventory_replenish\", \"purchase_apply\", \"safety_inspection\", \"sample_manage\"]',NULL,1,'2026-04-20 13:34:20',NULL);
/*!40000 ALTER TABLE `roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sync_logs`
--

DROP TABLE IF EXISTS `sync_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sync_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `sync_type` enum('RESERVATION','CART','ORDER','DISH') COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` enum('SUCCESS','FAILED','PENDING') COLLATE utf8mb4_unicode_ci NOT NULL,
  `request_data` json DEFAULT NULL,
  `response_data` json DEFAULT NULL,
  `error_message` text COLLATE utf8mb4_unicode_ci,
  `sync_time` datetime DEFAULT (now()),
  `duration` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ix_sync_logs_id` (`id`),
  CONSTRAINT `sync_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sync_logs`
--

LOCK TABLES `sync_logs` WRITE;
/*!40000 ALTER TABLE `sync_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `sync_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_settings`
--

DROP TABLE IF EXISTS `system_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_settings` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `key` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置键名',
  `value` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置值',
  `description` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '配置说明',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `key` (`key`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_settings`
--

LOCK TABLES `system_settings` WRITE;
/*!40000 ALTER TABLE `system_settings` DISABLE KEYS */;
INSERT INTO `system_settings` VALUES (1,'location_center_lat','34.7546','院区中心纬度','2026-04-17 10:32:12',NULL),(2,'location_center_lng','113.6289','院区中心经度','2026-04-17 10:32:12',NULL),(3,'location_radius_km','5','允许使用半径(km)','2026-04-17 10:32:12',NULL);
/*!40000 ALTER TABLE `system_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_addresses`
--

DROP TABLE IF EXISTS `user_addresses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_addresses` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '收货人姓名',
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '联系电话',
  `gateway` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '门户号/楼栋信息',
  `detail` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '详细地址',
  `is_default` tinyint(1) DEFAULT NULL COMMENT '是否默认地址',
  `is_last_used` tinyint(1) DEFAULT NULL COMMENT '是否上次使用',
  `created_at` datetime DEFAULT (now()),
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_user_addresses_id` (`id`),
  KEY `ix_user_addresses_user_id` (`user_id`),
  CONSTRAINT `user_addresses_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_addresses`
--

LOCK TABLES `user_addresses` WRITE;
/*!40000 ALTER TABLE `user_addresses` DISABLE KEYS */;
INSERT INTO `user_addresses` VALUES (1,20,'王彤','13526549862','B11','1楼',0,0,'2026-05-10 14:52:09','2026-05-10 15:09:09');
/*!40000 ALTER TABLE `user_addresses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `openid` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '微信OpenID',
  `unionid` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '微信UnionID',
  `nickname` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '昵称',
  `avatar_url` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '头像URL',
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '手机号',
  `house_number` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '户号',
  `employee_number` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '工号',
  `building` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '楼栋',
  `unit` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '单元',
  `room` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '房间号',
  `role` enum('resident','staff','staff_maintenance','staff_venue','staff_restaurant','manager','admin','director','reception','kitchen') COLLATE utf8mb4_unicode_ci DEFAULT 'resident',
  `status` enum('active','inactive','suspended') COLLATE utf8mb4_unicode_ci DEFAULT 'inactive' COMMENT '用户状态',
  `is_first_login` tinyint(1) DEFAULT '1' COMMENT '是否首次登录',
  `binding_completed` tinyint(1) DEFAULT '0' COMMENT '是否完成绑定',
  `subscribe_notifications` tinyint(1) DEFAULT '1' COMMENT '是否订阅通知',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `last_login_at` timestamp NULL DEFAULT NULL COMMENT '最后登录时间',
  `username` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '用户名',
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '密码哈希',
  `email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '邮箱',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否活跃',
  PRIMARY KEY (`id`),
  UNIQUE KEY `openid` (`openid`),
  UNIQUE KEY `unionid` (`unionid`),
  UNIQUE KEY `phone` (`phone`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `openid_2` (`openid`),
  KEY `idx_openid` (`openid`),
  KEY `idx_phone` (`phone`),
  KEY `idx_username` (`username`),
  KEY `idx_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,NULL,NULL,'住户',NULL,'13800138000',NULL,NULL,NULL,NULL,NULL,'resident','active',1,1,1,'2026-04-05 06:56:08','2026-04-16 07:34:24',NULL,'user1','$pbkdf2-sha256$29000$PSdEaE0pZcw5p1QKoXQOAQ$ZIlLemjnhjy2pr76BMj9ldAQ4di238u.sBQgBgK/Pmo',NULL,1),(15,NULL,NULL,'住户1',NULL,'13800138001',NULL,NULL,NULL,NULL,NULL,'resident','active',1,0,1,'2026-03-26 05:03:05','2026-04-09 05:14:58',NULL,'222','$pbkdf2-sha256$29000$fE9JSSnF2BtD6H2v1drbmw$ViMuMSpDaRV6zSR.siM4jiHmTYzj5rcZ8TJubAhFP3g',NULL,1),(18,NULL,NULL,'工作人员',NULL,'13800138003',NULL,NULL,NULL,NULL,NULL,'staff','active',1,0,1,'2026-03-26 05:51:32','2026-03-26 06:23:39',NULL,'13800138003','$pbkdf2-sha256$29000$nROCcM6Zc86ZEyIEoPS.Fw$fyfd9Ozt6CoXCq14uFP6GLfWY/s/el1eIQQWjhr2fNE',NULL,1),(19,NULL,NULL,'后台管理员',NULL,'13800138005',NULL,NULL,NULL,NULL,NULL,'admin','active',1,0,1,'2026-03-26 05:57:01','2026-05-08 01:38:05',NULL,'admin','$2b$12$GjJXXa4A0QYhTjTRCNeYd.KaYur0cUlN1zxlEsLTjXbAwI1d3nKyO',NULL,1),(20,NULL,NULL,'科长1',NULL,'13800138045',NULL,NULL,NULL,NULL,NULL,'admin','active',1,0,1,'2026-03-26 06:18:25','2026-05-08 08:53:18',NULL,'123','$2b$12$ThN90.xrQcEKkMUoABC3LO72rlxy81B4Gl5daC495Fc6QkEvzSc3a',NULL,1),(24,NULL,NULL,'维修',NULL,'13800138006',NULL,NULL,NULL,NULL,NULL,'staff_maintenance','active',1,0,1,'2026-03-31 04:21:00','2026-03-31 04:29:53',NULL,'13800138006','$pbkdf2-sha256$29000$d27t/R/j3HvPuZfyXqsVQg$Ul0LbsiBpScLVo3u67lO7wDHAkGlHhdVjBmV33U6Nfg',NULL,1),(25,NULL,NULL,'餐厅',NULL,'13800138007',NULL,NULL,NULL,NULL,NULL,'staff_restaurant','active',1,0,1,'2026-03-31 05:08:29','2026-03-31 05:09:05',NULL,'13800138007','$pbkdf2-sha256$29000$ac05p9Ta2/ufs7a2dg6hdA$Q9YgcEAxTBw6wePVU/2pgmH5CZA0Dsk7FqHhi6K5a6U',NULL,1),(26,NULL,NULL,'场馆',NULL,'13800138008',NULL,NULL,NULL,NULL,NULL,'staff_venue','active',1,0,1,'2026-03-31 06:26:02','2026-03-31 06:26:32',NULL,'13800138008','$pbkdf2-sha256$29000$SQnhHKMUAkDI2Zuzdq51bg$H49ADHC4I3/J30zZVUQGopK6DwZq7sFLD25nOpoj1eo',NULL,1),(27,NULL,NULL,'abc',NULL,'13800138009',NULL,NULL,NULL,NULL,NULL,'resident','active',1,0,1,'2026-04-01 08:01:58','2026-04-05 06:04:24',NULL,'13800138009','$pbkdf2-sha256$29000$n5PS.h9jjBHivNdaS4lx7g$t2VjwX5F1R/pF9yR/Ocd7e4tuLfUoN0AHqzhL2w4nrE',NULL,1),(32,NULL,NULL,'总台',NULL,'13900139001',NULL,NULL,NULL,NULL,NULL,'reception','inactive',1,0,1,'2026-04-20 06:19:40','2026-04-20 08:49:27',NULL,'reception','$2b$12$GVKioV/adP3Hkyv2K.aTgOm.POkC41vT.UDhLrX1PlTT8MUVJB8S6','reception@example.com',1),(33,NULL,NULL,'后厨',NULL,'13900139002',NULL,NULL,NULL,NULL,NULL,'kitchen','inactive',1,0,1,'2026-04-20 06:19:40','2026-04-20 08:49:27',NULL,'kitchen','$2b$12$TU.AmfSOX/MeNF0EiWYFJ.85N4u7J5LwdjEuLM4/MBkaGHLzX492C','kitchen@example.com',1),(34,NULL,NULL,'工作人员2',NULL,'13800138040',NULL,NULL,NULL,NULL,NULL,'staff_maintenance','active',1,0,1,'2026-05-11 07:25:25','2026-05-11 07:26:13',NULL,'工作人员维修2','$2b$12$zHlvfFMpbzdTT4kntxXcm.c4x3nN64nDMi4QnMgiHTDA.Xnx.TSxe',NULL,1),(35,NULL,NULL,'www',NULL,'13800138011',NULL,NULL,NULL,NULL,NULL,'resident','active',1,0,1,'2026-05-12 03:38:22','2026-05-12 03:38:39',NULL,'13800138011','$2b$12$W51CSliuJ2Ej02vdGCEO6OR0n3.QAR2ZTe4AnYTDrhvsXd6tpWMnu',NULL,1),(36,NULL,NULL,'场馆2',NULL,'13800138014',NULL,NULL,NULL,NULL,NULL,'staff_venue','active',1,0,1,'2026-05-13 01:55:53','2026-05-13 01:56:41',NULL,'13800138014','$2b$12$IQ2u5AQLPZ3yej/qoPbD1Ot51vZ6W2ktpPFQhXZSQoxM1N5haIfT2',NULL,1);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venue_facilities`
--

DROP TABLE IF EXISTS `venue_facilities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venue_facilities` (
  `id` int NOT NULL AUTO_INCREMENT,
  `venue_id` int NOT NULL COMMENT '场馆ID',
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '设施名称',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '设施描述',
  `is_active` tinyint(1) DEFAULT NULL COMMENT '是否可用',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `ix_venue_facilities_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venue_facilities`
--

LOCK TABLES `venue_facilities` WRITE;
/*!40000 ALTER TABLE `venue_facilities` DISABLE KEYS */;
/*!40000 ALTER TABLE `venue_facilities` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venue_staff`
--

DROP TABLE IF EXISTS `venue_staff`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venue_staff` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `name` varchar(100) NOT NULL COMMENT '姓名',
  `phone` varchar(20) NOT NULL COMMENT '联系电话',
  `venue_type` varchar(50) DEFAULT NULL COMMENT '所属场馆类型代码',
  `status` varchar(20) DEFAULT 'active' COMMENT '状态：active-在职，inactive-离职',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='场馆工作人员表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venue_staff`
--

LOCK TABLES `venue_staff` WRITE;
/*!40000 ALTER TABLE `venue_staff` DISABLE KEYS */;
/*!40000 ALTER TABLE `venue_staff` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venue_staff_relation`
--

DROP TABLE IF EXISTS `venue_staff_relation`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venue_staff_relation` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `venue_id` int NOT NULL COMMENT '场馆ID',
  `staff_id` int NOT NULL COMMENT '工作人员ID（用户ID）',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_venue_staff` (`venue_id`,`staff_id`),
  KEY `staff_id` (`staff_id`),
  CONSTRAINT `venue_staff_relation_ibfk_1` FOREIGN KEY (`venue_id`) REFERENCES `venues` (`id`),
  CONSTRAINT `venue_staff_relation_ibfk_2` FOREIGN KEY (`staff_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='场馆工作人员关联表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venue_staff_relation`
--

LOCK TABLES `venue_staff_relation` WRITE;
/*!40000 ALTER TABLE `venue_staff_relation` DISABLE KEYS */;
INSERT INTO `venue_staff_relation` VALUES (12,2,26,'2026-04-15 16:38:34'),(13,5,26,'2026-04-15 19:27:58'),(14,3,26,'2026-04-16 15:34:37'),(15,8,26,'2026-05-08 17:31:10'),(16,1,26,'2026-05-13 10:18:48'),(17,1,36,'2026-05-13 10:18:48');
/*!40000 ALTER TABLE `venue_staff_relation` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venue_types`
--

DROP TABLE IF EXISTS `venue_types`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venue_types` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `type_code` varchar(50) NOT NULL COMMENT '场景类型代码',
  `name` varchar(100) NOT NULL COMMENT '场景名称',
  `icon` varchar(10) DEFAULT 0xF09F8FA0 COMMENT '图标emoji',
  `description` text COMMENT '场景描述',
  `time_interval` int DEFAULT '60' COMMENT '时间间隔（分钟）',
  `start_hour` decimal(4,1) DEFAULT '9.0' COMMENT '开始时间',
  `end_hour` decimal(4,1) DEFAULT '21.0' COMMENT '结束时间',
  `capacity` int DEFAULT '1' COMMENT '容纳人数',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否启用',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `type_code` (`type_code`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='场景类型表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venue_types`
--

LOCK TABLES `venue_types` WRITE;
/*!40000 ALTER TABLE `venue_types` DISABLE KEYS */;
INSERT INTO `venue_types` VALUES (1,'pingpong','乒乓球场','🏓','室内乒乓球场地',60,9.0,21.0,4,1,'2026-04-15 10:51:15',NULL),(2,'badminton','羽毛球场','🏸','室内羽毛球场地',60,9.0,21.0,2,1,'2026-04-15 10:51:15',NULL),(3,'barber','理发店','💈','专业理发服务',30,9.0,21.0,3,1,'2026-04-15 10:51:15',NULL),(4,'basketball','篮球场','🏀','室外篮球场',60,9.0,21.0,10,1,'2026-04-15 20:06:16',NULL),(5,'football','足球场','⚽','室外足球场',90,8.0,22.0,22,1,'2026-04-15 20:06:16',NULL),(6,'swimming','游泳馆','🏊','室内游泳馆',60,8.0,20.0,50,1,'2026-04-15 20:06:16',NULL),(7,'gym','健身房','💪','综合健身房',60,6.0,22.0,30,1,'2026-04-15 20:06:16',NULL),(8,'tennis','网球场','🎾','室外网球场',60,8.0,21.0,2,1,'2026-04-15 20:06:16',NULL),(9,'table_tennis','台球室','🎱','台球娱乐室',60,10.0,23.0,8,1,'2026-04-15 20:06:16',NULL),(10,'beauty','美容室','💅','美容护肤服务',60,10.0,20.0,2,1,'2026-04-15 20:06:16',NULL),(11,'massage','按摩室','💆','专业按摩服务',60,10.0,22.0,3,1,'2026-04-15 20:06:16',NULL),(12,'laundry','洗衣房','🧺','自助洗衣服务',30,7.0,23.0,6,1,'2026-04-15 20:06:16',NULL),(13,'reading','阅览室','📚','安静阅读空间',60,8.0,21.0,20,1,'2026-04-15 20:06:16',NULL),(14,'meeting','会议室','👥','小型会议室',60,8.0,22.0,10,1,'2026-04-15 20:06:16',NULL),(15,'activity','活动室','🎉','多功能活动室',90,8.0,22.0,50,1,'2026-04-15 20:06:16',NULL),(16,'classroom','教室','📖','培训教室',90,8.0,21.0,25,1,'2026-04-15 20:06:16',NULL),(17,'music','音乐室','🎵','音乐练习室',60,9.0,21.0,4,1,'2026-04-15 20:06:16',NULL),(18,'dance','舞蹈室','💃','舞蹈练习室',60,9.0,21.0,15,1,'2026-04-15 20:06:16',NULL),(19,'zixishi','自习室','🏠',NULL,60,1.0,23.0,10,1,'2026-04-22 10:15:41',NULL);
/*!40000 ALTER TABLE `venue_types` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venues`
--

DROP TABLE IF EXISTS `venues`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venues` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '场馆名称',
  `venue_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '场馆类型',
  `address` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '地址',
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '联系电话',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '场馆描述',
  `capacity` int DEFAULT NULL COMMENT '容纳人数',
  `open_time_mon` time DEFAULT NULL COMMENT '周一开放时间',
  `close_time_mon` time DEFAULT NULL COMMENT '周一关闭时间',
  `open_time_tue` time DEFAULT NULL COMMENT '周二开放时间',
  `close_time_tue` time DEFAULT NULL COMMENT '周二关闭时间',
  `open_time_wed` time DEFAULT NULL COMMENT '周三开放时间',
  `close_time_wed` time DEFAULT NULL COMMENT '周三关闭时间',
  `open_time_thu` time DEFAULT NULL COMMENT '周四开放时间',
  `close_time_thu` time DEFAULT NULL COMMENT '周四关闭时间',
  `open_time_fri` time DEFAULT NULL COMMENT '周五开放时间',
  `close_time_fri` time DEFAULT NULL COMMENT '周五关闭时间',
  `open_time_sat` time DEFAULT NULL COMMENT '周六开放时间',
  `close_time_sat` time DEFAULT NULL COMMENT '周六关闭时间',
  `open_time_sun` time DEFAULT NULL COMMENT '周日开放时间',
  `close_time_sun` time DEFAULT NULL COMMENT '周日关闭时间',
  `is_active` tinyint(1) DEFAULT NULL COMMENT '是否启用',
  `created_at` datetime DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `ix_venues_id` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venues`
--

LOCK TABLES `venues` WRITE;
/*!40000 ALTER TABLE `venues` DISABLE KEYS */;
INSERT INTO `venues` VALUES (1,'乒乓球场','pingpong','院区体育馆','13800138008','标准乒乓球场地',10,'05:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','08:00:00','21:00:00','07:00:00','21:00:00','06:00:00','21:00:00','09:00:00','21:00:00',1,'2026-04-07 13:20:46','2026-04-16 16:28:52'),(2,'羽毛球场','badminton','院区体育馆','13800138008','标准羽毛球场地',8,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',1,'2026-04-07 13:20:46',NULL),(3,'理发店','barber','院区服务中心','13800138009','院区理发服务',4,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',1,'2026-04-07 13:20:46',NULL),(5,'篮球场','basketball','小区西边','13800138010','',1,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',1,'2026-04-15 19:27:51','2026-04-15 20:06:16'),(6,'123','zixishi','','','',1,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',0,'2026-04-22 10:15:57','2026-04-22 10:19:25'),(7,'123','zixishi','123','123','',100,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',0,'2026-04-22 10:21:53','2026-04-22 10:22:06'),(8,'音乐室','music','活动中心','13526559877','',100,'09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00','09:00:00','21:00:00',1,'2026-05-08 15:49:02',NULL);
/*!40000 ALTER TABLE `venues` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `whitelist`
--

DROP TABLE IF EXISTS `whitelist`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `whitelist` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` int NOT NULL COMMENT '用户ID',
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '手机号（备用匹配）',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `created_by` int DEFAULT NULL COMMENT '创建人ID',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT 'pending',
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `whitelist_created_by_fk` (`created_by`),
  CONSTRAINT `whitelist_created_by_fk` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`),
  CONSTRAINT `whitelist_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='白名单表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `whitelist`
--

LOCK TABLES `whitelist` WRITE;
/*!40000 ALTER TABLE `whitelist` DISABLE KEYS */;
INSERT INTO `whitelist` VALUES (1,19,NULL,'2026-04-17 10:39:03',19,'pending'),(2,20,NULL,'2026-04-17 10:39:03',19,'pending'),(3,24,NULL,'2026-04-17 10:39:03',19,'pending'),(4,25,NULL,'2026-04-17 10:39:03',19,'pending'),(5,26,NULL,'2026-04-17 10:39:03',19,'pending'),(7,33,'13900139002','2026-04-21 13:28:52',19,'pending'),(8,32,'13900139001','2026-04-21 13:28:54',19,'pending'),(10,18,'13800138003','2026-05-08 12:52:07',19,'pending'),(11,27,'13800138009','2026-05-08 12:52:11',19,'pending'),(15,36,'13800138014','2026-05-13 09:56:45',19,'pending');
/*!40000 ALTER TABLE `whitelist` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `work_orders`
--

DROP TABLE IF EXISTS `work_orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `work_orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `reporter_id` int NOT NULL,
  `assigned_to` int DEFAULT NULL,
  `status` enum('SUBMITTED','ASSIGNED','PROCESSING','PENDING_AUDIT','COMPLETED','REJECTED') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'SUBMITTED',
  `images` json DEFAULT NULL,
  `reject_reason` text COLLATE utf8mb4_unicode_ci,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'other',
  PRIMARY KEY (`id`),
  KEY `idx_reporter_id` (`reporter_id`),
  KEY `idx_assigned_to` (`assigned_to`),
  KEY `idx_status` (`status`),
  CONSTRAINT `work_orders_ibfk_1` FOREIGN KEY (`reporter_id`) REFERENCES `users` (`id`),
  CONSTRAINT `work_orders_ibfk_2` FOREIGN KEY (`assigned_to`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `work_orders`
--

LOCK TABLES `work_orders` WRITE;
/*!40000 ALTER TABLE `work_orders` DISABLE KEYS */;
INSERT INTO `work_orders` VALUES (3,'空调维修请求','客厅空调不制冷',1,NULL,'SUBMITTED',NULL,NULL,'2026-04-18 10:30:00','2026-04-20 15:47:13','other'),(4,'水管漏水','卫生间水管漏水严重',15,24,'PROCESSING',NULL,NULL,'2026-04-18 14:20:00','2026-04-20 15:47:13','other'),(5,'电器故障','洗衣机无法启动',18,24,'COMPLETED',NULL,NULL,'2026-04-17 09:15:00','2026-04-20 15:47:13','other'),(6,'门禁维修','单元门门禁刷卡无效',19,24,'COMPLETED',NULL,NULL,'2026-04-16 16:45:00','2026-04-20 15:47:13','other'),(7,'电梯维护','3号电梯运行异常',20,NULL,'SUBMITTED',NULL,NULL,'2026-04-20 08:00:00','2026-04-20 15:47:13','other'),(8,'网络问题','家里网络连接不稳定',24,26,'ASSIGNED',NULL,NULL,'2026-04-19 11:30:00','2026-04-20 15:47:13','other'),(9,'墙面修补','卧室墙面有裂缝',25,NULL,'SUBMITTED',NULL,NULL,'2026-04-19 15:00:00','2026-04-20 15:47:13','other'),(10,'灯具更换','走廊灯不亮',26,24,'PROCESSING',NULL,NULL,'2026-04-18 09:00:00','2026-04-20 15:47:13','other'),(11,'下水道堵塞','厨房下水道堵塞',27,24,'COMPLETED',NULL,NULL,'2026-04-15 10:00:00','2026-04-20 15:47:13','other'),(12,'热水器维修','电热水器加热慢',32,NULL,'SUBMITTED',NULL,NULL,'2026-04-20 07:30:00','2026-04-20 15:47:13','other'),(13,'窗户维修','阳台窗户关不严',33,24,'PENDING_AUDIT',NULL,NULL,'2026-04-17 14:00:00','2026-04-20 15:47:13','other'),(14,'门铃维修','门铃不响',1,NULL,'REJECTED',NULL,NULL,'2026-04-16 11:00:00','2026-04-20 15:47:13','other');
/*!40000 ALTER TABLE `work_orders` ENABLE KEYS */;
UNLOCK TABLES;
SET @@SESSION.SQL_LOG_BIN = @MYSQLDUMP_TEMP_LOG_BIN;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-05-13 11:37:51
