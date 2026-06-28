class UnderwritingValidator:
    @staticmethod
    def validate(data: dict) -> tuple[list[str], int]:
        """
        Validates the parsed underwriting data.
        Returns a tuple of (warnings_list, data_quality_score).
        """
        warnings = []
        data_quality_score = 100
        
        # 1. Age validation: Age >= 18, Age <= 100
        age = data.get("applicant_age")
        if age is not None:
            if age < 18:
                warnings.append(f"Applicant age ({age}) is below the minimum threshold of 18.")
            elif age > 100:
                warnings.append(f"Applicant age ({age}) exceeds the maximum allowed age of 100.")
                
        # 2. Credit Score validation: 300 - 850
        credit = data.get("credit_score")
        if credit is not None:
            if credit < 300 or credit > 850:
                warnings.append(f"Credit score ({credit}) is out of the standard 300-850 range.")
                
        # 3. Annual Mileage validation: Mileage > 0
        mileage = data.get("annual_mileage")
        if mileage is not None:
            if mileage <= 0:
                warnings.append(f"Annual mileage ({mileage}) must be greater than 0.")
                
        # 4. Previous Claims validation: Claims >= 0
        claims = data.get("previous_claims")
        if claims is not None:
            if claims < 0:
                warnings.append(f"Previous claims count ({claims}) cannot be negative.")
                
        # 5. Vehicle Age validation: Vehicle Age >= 0
        vehicle_age = data.get("vehicle_age")
        if vehicle_age is not None:
            if vehicle_age < 0:
                warnings.append(f"Vehicle age ({vehicle_age}) cannot be negative.")
                
        # 6. Consistency validation: driving experience shouldn't exceed applicant age minus 15
        experience = data.get("driving_experience")
        if experience is not None and age is not None:
            if experience < 0:
                warnings.append(f"Driving experience ({experience}) cannot be negative.")
            elif experience > (age - 15):
                warnings.append(f"Driving experience ({experience} years) is inconsistent with applicant age ({age} years).")
                
        return warnings
