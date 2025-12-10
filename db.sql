-- MySQL dump 10.13  Distrib 8.0.43, for Linux (x86_64)
--
-- Host: localhost    Database: oco2cite
-- ------------------------------------------------------
-- Server version	8.0.43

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

--
-- Table structure for table `authors`
--

DROP TABLE IF EXISTS `authors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `authors` (
  `aID` int unsigned NOT NULL AUTO_INCREMENT,
  `lastName` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `firstInitial` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `middleInitial` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  `suffix` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  PRIMARY KEY (`aID`),
  UNIQUE KEY `lastName` (`lastName`,`firstInitial`,`middleInitial`,`suffix`)
) ENGINE=InnoDB AUTO_INCREMENT=38155 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `authorsCopy`
--

DROP TABLE IF EXISTS `authorsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `authorsCopy` (
  `aID` int unsigned NOT NULL AUTO_INCREMENT,
  `lastName` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `firstInitial` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `middleInitial` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  `suffix` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`aID`),
  UNIQUE KEY `lastName` (`lastName`,`firstInitial`,`middleInitial`,`suffix`)
) ENGINE=InnoDB AUTO_INCREMENT=36861 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `contacts`
--

DROP TABLE IF EXISTS `contacts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `contacts` (
  `cID` int unsigned NOT NULL AUTO_INCREMENT,
  `first` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `last` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  PRIMARY KEY (`cID`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `contactsCopy`
--

DROP TABLE IF EXISTS `contactsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `contactsCopy` (
  `cID` int unsigned NOT NULL AUTO_INCREMENT,
  `first` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `last` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `email` varchar(100) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`cID`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `highlights`
--

DROP TABLE IF EXISTS `highlights`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `highlights` (
  `cID` int unsigned DEFAULT NULL,
  `pID` int unsigned NOT NULL,
  `ranking` int DEFAULT NULL,
  `instance` int DEFAULT NULL,
  `filename` varchar(250) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  PRIMARY KEY (`pID`),
  KEY `fk_cID` (`cID`),
  CONSTRAINT `fk_cID` FOREIGN KEY (`cID`) REFERENCES `contacts` (`cID`) ON DELETE CASCADE,
  CONSTRAINT `fk_pID` FOREIGN KEY (`pID`) REFERENCES `publications` (`pID`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `highlightsCopy`
--

DROP TABLE IF EXISTS `highlightsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `highlightsCopy` (
  `cID` int unsigned DEFAULT NULL,
  `pID` int unsigned NOT NULL,
  `ranking` int DEFAULT NULL,
  `instance` int DEFAULT NULL,
  `filename` varchar(250) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`pID`),
  KEY `fk_cID` (`cID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `instruments`
--

DROP TABLE IF EXISTS `instruments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instruments` (
  `iID` int unsigned NOT NULL AUTO_INCREMENT,
  `instrumentName` varchar(250) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  PRIMARY KEY (`iID`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `instrumentsCopy`
--

DROP TABLE IF EXISTS `instrumentsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `instrumentsCopy` (
  `iID` int unsigned NOT NULL AUTO_INCREMENT,
  `instrumentName` varchar(250) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`iID`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `journals`
--

DROP TABLE IF EXISTS `journals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `journals` (
  `jID` int unsigned NOT NULL AUTO_INCREMENT,
  `jName` varchar(250) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  PRIMARY KEY (`jID`),
  UNIQUE KEY `journalName` (`jName`)
) ENGINE=InnoDB AUTO_INCREMENT=2660 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `journalsCopy`
--

DROP TABLE IF EXISTS `journalsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `journalsCopy` (
  `jID` int unsigned NOT NULL AUTO_INCREMENT,
  `jName` varchar(250) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`jID`),
  UNIQUE KEY `journalName` (`jName`)
) ENGINE=InnoDB AUTO_INCREMENT=2532 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `newPublications`
--

DROP TABLE IF EXISTS `newPublications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `newPublications` (
  `nID` int unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(250) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `authors` varchar(250) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `journal` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `cID` int unsigned DEFAULT NULL,
  `reviewStatus` enum('unassigned','under_review','pending_upload','valid','rejected') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL DEFAULT 'unassigned',
  `link` varchar(750) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `comments` text COLLATE utf8mb4_0900_as_ci,
  PRIMARY KEY (`nID`),
  UNIQUE KEY `title` (`title`),
  KEY `cID` (`cID`),
  CONSTRAINT `newpublications_ibfk_1` FOREIGN KEY (`cID`) REFERENCES `contacts` (`cID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1857254 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `newPublicationsCopy`
--

DROP TABLE IF EXISTS `newPublicationsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `newPublicationsCopy` (
  `nID` int unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(250) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `authors` varchar(250) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `journal` varchar(64) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `cID` int unsigned DEFAULT NULL,
  `reviewStatus` enum('unassigned','under_review','pending_upload','valid','rejected') CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL DEFAULT 'unassigned',
  `link` varchar(750) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`nID`),
  UNIQUE KEY `title` (`title`),
  KEY `cID` (`cID`)
) ENGINE=InnoDB AUTO_INCREMENT=392515 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `publications`
--

DROP TABLE IF EXISTS `publications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `publications` (
  `pID` int unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `year` year NOT NULL DEFAULT '0000',
  `doi` varchar(75) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  `volume` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  `number` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  `pages` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  `sID` int unsigned NOT NULL,
  `jID` int unsigned NOT NULL,
  `aID` int unsigned NOT NULL,
  `fullAuthorIds` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `reviewed` tinyint(1) NOT NULL DEFAULT '0',
  `dispenseDate` datetime DEFAULT NULL,
  `highlight` tinyint(1) NOT NULL DEFAULT '0',
  `dateSubmitted` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `iID` int unsigned NOT NULL,
  `authorString` mediumtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  `product_l1Radiance` tinyint(1) NOT NULL DEFAULT '0',
  `product_l2Xco2` tinyint(1) NOT NULL DEFAULT '0',
  `product_l3Xco2` tinyint(1) NOT NULL DEFAULT '0',
  `product_l2Sif` tinyint(1) NOT NULL DEFAULT '0',
  `product_l3Sif` tinyint(1) NOT NULL DEFAULT '0',
  `product_l4Flux` tinyint(1) NOT NULL DEFAULT '0',
  `product_other` tinyint(1) NOT NULL DEFAULT '0',
  `topic_calibration` tinyint(1) NOT NULL DEFAULT '0',
  `topic_absco` tinyint(1) NOT NULL DEFAULT '0',
  `topic_retrievalAlgorithm` tinyint(1) NOT NULL DEFAULT '0',
  `topic_validation` tinyint(1) NOT NULL DEFAULT '0',
  `topic_uncertainty` tinyint(1) NOT NULL DEFAULT '0',
  `topic_urbanLocal` tinyint(1) NOT NULL DEFAULT '0',
  `topic_atmosphericInversion` tinyint(1) NOT NULL DEFAULT '0',
  `topic_carbonClimateInteractions` tinyint(1) NOT NULL DEFAULT '0',
  `topic_carbonWaterInteractions` tinyint(1) NOT NULL DEFAULT '0',
  `topic_societalImpacts` tinyint(1) NOT NULL DEFAULT '0',
  `topic_other` tinyint(1) NOT NULL DEFAULT '0',
  `country` varchar(250) COLLATE utf8mb4_0900_as_ci DEFAULT NULL,
  PRIMARY KEY (`pID`),
  UNIQUE KEY `doi` (`doi`),
  KEY `fk_aID` (`aID`),
  KEY `fk_jID` (`jID`),
  KEY `fk_iID` (`iID`),
  KEY `fk_sID` (`sID`),
  CONSTRAINT `fk_aID` FOREIGN KEY (`aID`) REFERENCES `authors` (`aID`) ON DELETE CASCADE,
  CONSTRAINT `fk_iID` FOREIGN KEY (`iID`) REFERENCES `instruments` (`iID`) ON DELETE CASCADE,
  CONSTRAINT `fk_jID` FOREIGN KEY (`jID`) REFERENCES `journals` (`jID`) ON DELETE CASCADE,
  CONSTRAINT `fk_sID` FOREIGN KEY (`sID`) REFERENCES `statuses` (`sID`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10508 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `publicationsCopy`
--

DROP TABLE IF EXISTS `publicationsCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `publicationsCopy` (
  `pID` int unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(500) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `year` year NOT NULL DEFAULT '0000',
  `doi` varchar(75) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  `volume` varchar(30) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  `number` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  `pages` varchar(25) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci DEFAULT NULL,
  `sID` int unsigned NOT NULL,
  `jID` int unsigned NOT NULL,
  `aID` int unsigned NOT NULL,
  `fullAuthorIds` mediumtext CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  `reviewed` tinyint(1) NOT NULL DEFAULT '0',
  `dispenseDate` datetime DEFAULT NULL,
  `highlight` tinyint(1) NOT NULL DEFAULT '0',
  `dateSubmitted` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `iID` int unsigned NOT NULL,
  `authorString` text CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`pID`),
  UNIQUE KEY `doi` (`doi`),
  KEY `fk_aID` (`aID`),
  KEY `fk_jID` (`jID`),
  KEY `fk_iID` (`iID`),
  KEY `fk_sID` (`sID`)
) ENGINE=InnoDB AUTO_INCREMENT=9898 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `statuses`
--

DROP TABLE IF EXISTS `statuses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `statuses` (
  `sID` int unsigned NOT NULL AUTO_INCREMENT,
  `statusDescription` varchar(30) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_ci NOT NULL,
  PRIMARY KEY (`sID`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_as_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `statusesCopy`
--

DROP TABLE IF EXISTS `statusesCopy`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `statusesCopy` (
  `sID` int unsigned NOT NULL AUTO_INCREMENT,
  `statusDescription` varchar(30) CHARACTER SET utf8mb3 COLLATE utf8mb3_unicode_ci NOT NULL,
  PRIMARY KEY (`sID`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `testing`
--

DROP TABLE IF EXISTS `testing`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `testing` (
  `field` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-10-06 12:13:55
